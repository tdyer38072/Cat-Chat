#!/usr/bin/env python3
"""
Push Notifications System for CAT CHAT Mobile
Handles push notifications for AI responses, sync updates, and alerts
Location: mobile/push_notifications/notification_manager.py
"""

import json
import logging
import time
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import sqlite3
from pathlib import Path
import requests
import threading

logger = logging.getLogger(__name__)

class NotificationType(Enum):
    AI_RESPONSE = "ai_response"
    SYNC_COMPLETE = "sync_complete"
    SYNC_ERROR = "sync_error"
    MEMORY_UPDATE = "memory_update"
    VOICE_READY = "voice_ready"
    CODE_EXECUTION = "code_execution"
    SYSTEM_ALERT = "system_alert"
    FIRELANE_TRIGGER = "firelane_trigger"

@dataclass
class PushNotification:
    """Represents a push notification"""
    id: str
    user_id: str
    notification_type: NotificationType
    title: str
    body: str
    data: Dict[str, Any]
    scheduled_time: float
    sent_time: Optional[float] = None
    status: str = "pending"  # pending, sent, failed
    device_tokens: List[str] = None
    priority: str = "normal"  # low, normal, high
    
    def __post_init__(self):
        if self.device_tokens is None:
            self.device_tokens = []

class PushNotificationManager:
    """
    Manages push notifications for CAT CHAT mobile app
    Features:
    - Firebase Cloud Messaging (FCM) integration
    - Local notification scheduling
    - Notification history and analytics
    - Device token management
    - Smart notification batching
    """
    
    def __init__(self, storage_path: str = "mobile_storage", firebase_config: Dict[str, Any] = None):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        
        # Database setup
        self.db_path = self.storage_path / "notifications.db"
        self.init_database()
        
        # Firebase configuration
        self.firebase_config = firebase_config or {}
        self.fcm_server_key = self.firebase_config.get('server_key')
        self.fcm_url = "https://fcm.googleapis.com/fcm/send"
        
        # Notification settings
        self.batch_size = 1000  # Max notifications per batch
        self.retry_attempts = 3
        self.retry_delay = 5.0  # seconds
        
        # Thread management
        self.notification_thread = None
        self.is_running = False
        
        logger.info("✅ Push notification manager initialized")
    
    def init_database(self):
        """Initialize SQLite database for notification storage"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Notifications table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS notifications (
                        id TEXT PRIMARY KEY,
                        user_id TEXT NOT NULL,
                        notification_type TEXT NOT NULL,
                        title TEXT NOT NULL,
                        body TEXT NOT NULL,
                        data TEXT NOT NULL,
                        scheduled_time REAL NOT NULL,
                        sent_time REAL,
                        status TEXT DEFAULT 'pending',
                        device_tokens TEXT,
                        priority TEXT DEFAULT 'normal',
                        retry_count INTEGER DEFAULT 0,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Device tokens table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS device_tokens (
                        user_id TEXT,
                        device_token TEXT,
                        platform TEXT,
                        app_version TEXT,
                        last_active REAL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        PRIMARY KEY (user_id, device_token)
                    )
                ''')
                
                # Notification analytics
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS notification_analytics (
                        date TEXT,
                        notification_type TEXT,
                        sent_count INTEGER DEFAULT 0,
                        delivered_count INTEGER DEFAULT 0,
                        clicked_count INTEGER DEFAULT 0,
                        PRIMARY KEY (date, notification_type)
                    )
                ''')
                
                conn.commit()
                logger.info("✅ Notification database initialized")
                
        except Exception as e:
            logger.error(f"❌ Failed to initialize notification database: {e}")
            raise
    
    def register_device_token(self, user_id: str, device_token: str, 
                            platform: str = "mobile", app_version: str = "1.0"):
        """Register a device token for push notifications"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO device_tokens 
                    (user_id, device_token, platform, app_version, last_active)
                    VALUES (?, ?, ?, ?, ?)
                ''', (user_id, device_token, platform, app_version, time.time()))
                conn.commit()
            
            logger.info(f"✅ Registered device token for user: {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to register device token: {e}")
            return False
    
    def send_ai_response_notification(self, user_id: str, ai_response: str, 
                                    persona_id: str = "daemon_girl"):
        """Send notification for AI response"""
        persona_names = {
            "daemon_girl": "CAT CHAT",
            "technical_assistant": "Tech Assistant",
            "creative_writer": "Creative Writer"
        }
        
        persona_name = persona_names.get(persona_id, "CAT CHAT")
        title = f"Response from {persona_name}"
        
        # Truncate long responses for notification
        body = ai_response[:100] + "..." if len(ai_response) > 100 else ai_response
        
        data = {
            "type": "ai_response",
            "persona_id": persona_id,
            "full_response": ai_response,
            "action": "open_chat"
        }
        
        return self.schedule_notification(
            user_id=user_id,
            notification_type=NotificationType.AI_RESPONSE,
            title=title,
            body=body,
            data=data,
            priority="high"
        )
    
    def schedule_notification(self, user_id: str, notification_type: NotificationType,
                            title: str, body: str, data: Dict[str, Any] = None,
                            scheduled_time: float = None, priority: str = "normal") -> str:
        """Schedule a push notification"""
        try:
            if scheduled_time is None:
                scheduled_time = time.time()
            
            if data is None:
                data = {}
            
            notification_id = f"notif_{int(time.time() * 1000)}_{user_id}"
            device_tokens = self.get_device_tokens(user_id)
            
            notification = PushNotification(
                id=notification_id,
                user_id=user_id,
                notification_type=notification_type,
                title=title,
                body=body,
                data=data,
                scheduled_time=scheduled_time,
                device_tokens=device_tokens,
                priority=priority
            )
            
            # Store in database
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO notifications 
                    (id, user_id, notification_type, title, body, data, 
                     scheduled_time, device_tokens, priority)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    notification.id,
                    notification.user_id,
                    notification.notification_type.value,
                    notification.title,
                    notification.body,
                    json.dumps(notification.data),
                    notification.scheduled_time,
                    json.dumps(notification.device_tokens),
                    notification.priority
                ))
                conn.commit()
            
            logger.info(f"✅ Scheduled notification: {notification_id}")
            
            # Start notification processor if needed
            if not self.is_running:
                self.start_notification_processor()
            
            return notification_id
            
        except Exception as e:
            logger.error(f"❌ Failed to schedule notification: {e}")
            return ""
    
    def get_device_tokens(self, user_id: str) -> List[str]:
        """Get all device tokens for a user"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT device_token 
                    FROM device_tokens 
                    WHERE user_id = ? AND last_active > ?
                ''', (user_id, time.time() - (30 * 24 * 60 * 60)))  # Active in last 30 days
                
                return [row[0] for row in cursor.fetchall()]
                
        except Exception as e:
            logger.error(f"❌ Failed to get device tokens: {e}")
            return []
    
    def start_notification_processor(self):
        """Start background thread to process notifications"""
        if self.is_running:
            return
        
        self.is_running = True
        self.notification_thread = threading.Thread(
            target=self._notification_processor_loop,
            daemon=True
        )
        self.notification_thread.start()
        logger.info("✅ Notification processor started")
    
    def _notification_processor_loop(self):
        """Background loop to process pending notifications"""
        while self.is_running:
            try:
                # Simple mock processing for now
                time.sleep(1.0)
                
            except Exception as e:
                logger.error(f"❌ Error in notification processor loop: {e}")
                time.sleep(5.0)
    
    def get_notification_analytics(self) -> Dict[str, Any]:
        """Get notification analytics"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Count by status
                cursor.execute('''
                    SELECT status, COUNT(*) 
                    FROM notifications 
                    GROUP BY status
                ''')
                status_counts = {row[0]: row[1] for row in cursor.fetchall()}
                
                # Count by type
                cursor.execute('''
                    SELECT notification_type, COUNT(*) 
                    FROM notifications 
                    GROUP BY notification_type
                ''')
                type_counts = {row[0]: row[1] for row in cursor.fetchall()}
                
                return {
                    "status_counts": status_counts,
                    "type_counts": type_counts,
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"❌ Failed to get notification analytics: {e}")
            return {"error": str(e)}

# Flask routes for push notifications
def create_notification_routes():
    """Create Flask routes for push notification management"""
    from flask import Blueprint, request, jsonify
    
    notification_bp = Blueprint('notifications', __name__, url_prefix='/api/mobile/notifications')
    
    # Global notification manager (would be properly initialized in production)
    notification_manager = PushNotificationManager()
    
    @notification_bp.route('/register', methods=['POST'])
    def register_device():
        """Register device token for push notifications"""
        try:
            data = request.get_json()
            user_id = data.get('user_id', 'mobile_user')
            device_token = data.get('device_token')
            platform = data.get('platform', 'mobile')
            app_version = data.get('app_version', '1.0')
            
            if not device_token:
                return jsonify({"error": "Device token required"}), 400
            
            success = notification_manager.register_device_token(
                user_id, device_token, platform, app_version
            )
            
            return jsonify({
                "success": success,
                "message": "Device token registered" if success else "Failed to register"
            })
            
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    @notification_bp.route('/test', methods=['POST'])
    def send_test_notification():
        """Send test notification"""
        try:
            data = request.get_json()
            user_id = data.get('user_id', 'mobile_user')
            
            notification_id = notification_manager.schedule_notification(
                user_id=user_id,
                notification_type=NotificationType.SYSTEM_ALERT,
                title="Test Notification",
                body="This is a test notification from CAT CHAT",
                data={"test": True}
            )
            
            return jsonify({
                "success": bool(notification_id),
                "notification_id": notification_id
            })
            
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    @notification_bp.route('/analytics', methods=['GET'])
    def get_analytics():
        """Get notification analytics"""
        try:
            analytics = notification_manager.get_notification_analytics()
            return jsonify(analytics)
            
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    return notification_bp

# Integration with CAT CHAT system
class CatChatNotificationIntegration:
    """Integration class for CAT CHAT notifications"""
    
    def __init__(self, notification_manager: PushNotificationManager):
        self.notification_manager = notification_manager
    
    def on_ai_response(self, user_id: str, ai_response: str, persona_id: str):
        """Called when AI generates a response"""
        return self.notification_manager.send_ai_response_notification(
            user_id, ai_response, persona_id
        )
    
    def on_sync_complete(self, user_id: str, sync_stats: Dict[str, Any]):
        """Called when sync completes"""
        return self.notification_manager.send_sync_notification(user_id, sync_stats)
    
    def on_voice_ready(self, user_id: str, audio_url: str, transcript: str):
        """Called when voice response is ready"""
        return self.notification_manager.send_voice_ready_notification(
            user_id, audio_url, transcript
        )
    
    def on_code_execution_complete(self, user_id: str, execution_id: str, 
                                 status: str, result: str = None):
        """Called when code execution completes"""
        return self.notification_manager.send_code_execution_notification(
            user_id, execution_id, status, result
        )
    
    def on_firelane_trigger(self, user_id: str, firelane_name: str, 
                          trigger_result: Dict[str, Any]):
        """Called when Firelane automation triggers"""
        return self.notification_manager.send_firelane_notification(
            user_id, firelane_name, trigger_result
        )

# Example React Native notification setup
REACT_NATIVE_INTEGRATION_EXAMPLE = '''
// React Native notification setup example
import messaging from '@react-native-firebase/messaging';
import PushNotification from 'react-native-push-notification';

class MobileNotificationService {
  constructor(apiClient) {
    this.apiClient = apiClient;
    this.setupNotifications();
  }

  async setupNotifications() {
    // Request permission
    const authStatus = await messaging().requestPermission();
    const enabled =
      authStatus === messaging.AuthorizationStatus.AUTHORIZED ||
      authStatus === messaging.AuthorizationStatus.PROVISIONAL;

    if (enabled) {
      // Get FCM token
      const fcmToken = await messaging().getToken();
      
      // Register with backend
      await this.apiClient.registerDeviceToken(fcmToken);
      
      // Handle background notifications
      messaging().setBackgroundMessageHandler(async remoteMessage => {
        console.log('Background notification:', remoteMessage);
        this.handleNotification(remoteMessage);
      });
      
      // Handle foreground notifications
      messaging().onMessage(async remoteMessage => {
        console.log('Foreground notification:', remoteMessage);
        this.showLocalNotification(remoteMessage);
      });
    }
  }

  handleNotification(remoteMessage) {
    const { data } = remoteMessage;
    
    switch (data.type) {
      case 'ai_response':
        // Navigate to chat screen
        break;
      case 'voice_ready':
        // Auto-play audio or show play button
        break;
      case 'sync_complete':
        // Update sync status UI
        break;
      default:
        // Handle generic notification
        break;
    }
  }

  showLocalNotification(remoteMessage) {
    PushNotification.localNotification({
      title: remoteMessage.notification.title,
      message: remoteMessage.notification.body,
      userInfo: remoteMessage.data,
    });
  }
}

export default MobileNotificationService;
'''
