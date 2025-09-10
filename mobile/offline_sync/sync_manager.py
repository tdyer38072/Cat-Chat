#!/usr/bin/env python3
"""
Offline Sync Manager for CAT CHAT Mobile
Handles offline-first functionality and sync when online
Location: mobile/offline_sync/sync_manager.py
"""

import sqlite3
import json
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from pathlib import Path
import threading
import asyncio
from dataclasses import dataclass, asdict
from enum import Enum

logger = logging.getLogger(__name__)

class SyncStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CONFLICT = "conflict"

@dataclass
class OfflineAction:
    """Represents an action performed while offline"""
    id: str
    action_type: str  # 'chat', 'voice', 'memory_search', etc.
    data: Dict[str, Any]
    timestamp: float
    user_id: str
    status: str = SyncStatus.PENDING.value
    retry_count: int = 0
    error_message: Optional[str] = None

class OfflineSyncManager:
    """
    Manages offline functionality and synchronization for mobile app
    Features:
    - Local SQLite storage for offline actions
    - Queue management for when connection is restored
    - Conflict resolution for simultaneous edits
    - Background sync with retry logic
    """
    
    def __init__(self, storage_path: str = "mobile_storage", user_id: str = "mobile_user"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        self.user_id = user_id
        
        # Database setup
        self.db_path = self.storage_path / "offline_sync.db"
        self.init_database()
        
        # Sync settings
        self.max_retries = 3
        self.retry_delay = 5.0  # seconds
        self.batch_size = 10
        self.sync_lock = threading.Lock()
        self.is_syncing = False
        
        # Callbacks
        self.on_sync_progress = None
        self.on_sync_complete = None
        self.on_sync_error = None
        
        logger.info(f"✅ Offline sync manager initialized for user: {user_id}")
    
    def init_database(self):
        """Initialize SQLite database for offline storage"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Offline actions queue
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS offline_actions (
                        id TEXT PRIMARY KEY,
                        action_type TEXT NOT NULL,
                        data TEXT NOT NULL,
                        timestamp REAL NOT NULL,
                        user_id TEXT NOT NULL,
                        status TEXT DEFAULT 'pending',
                        retry_count INTEGER DEFAULT 0,
                        error_message TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Local conversations storage
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS local_conversations (
                        id TEXT PRIMARY KEY,
                        user_message TEXT NOT NULL,
                        ai_response TEXT NOT NULL,
                        persona_id TEXT NOT NULL,
                        timestamp REAL NOT NULL,
                        user_id TEXT NOT NULL,
                        synced BOOLEAN DEFAULT FALSE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Sync metadata
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS sync_metadata (
                        key TEXT PRIMARY KEY,
                        value TEXT NOT NULL,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                conn.commit()
                logger.info("✅ Offline sync database initialized")
                
        except Exception as e:
            logger.error(f"❌ Failed to initialize offline sync database: {e}")
            raise
    
    def queue_offline_action(self, action_type: str, data: Dict[str, Any]) -> str:
        """Queue an action to be processed when online"""
        try:
            action_id = f"{action_type}_{int(time.time() * 1000)}_{self.user_id}"
            
            offline_action = OfflineAction(
                id=action_id,
                action_type=action_type,
                data=data,
                timestamp=time.time(),
                user_id=self.user_id
            )
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO offline_actions 
                    (id, action_type, data, timestamp, user_id, status, retry_count)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    offline_action.id,
                    offline_action.action_type,
                    json.dumps(offline_action.data),
                    offline_action.timestamp,
                    offline_action.user_id,
                    offline_action.status,
                    offline_action.retry_count
                ))
                conn.commit()
            
            logger.info(f"✅ Queued offline action: {action_type} (ID: {action_id})")
            return action_id
            
        except Exception as e:
            logger.error(f"❌ Failed to queue offline action: {e}")
            return ""
    
    def store_conversation_locally(self, user_message: str, ai_response: str, 
                                 persona_id: str) -> str:
        """Store conversation locally for offline access"""
        try:
            conversation_id = f"local_conv_{int(time.time() * 1000)}_{self.user_id}"
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO local_conversations 
                    (id, user_message, ai_response, persona_id, timestamp, user_id, synced)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    conversation_id,
                    user_message,
                    ai_response,
                    persona_id,
                    time.time(),
                    self.user_id,
                    False
                ))
                conn.commit()
            
            logger.info(f"✅ Stored conversation locally: {conversation_id}")
            return conversation_id
            
        except Exception as e:
            logger.error(f"❌ Failed to store conversation locally: {e}")
            return ""
    
    def get_local_conversations(self, limit: int = 50, 
                              include_synced: bool = True) -> List[Dict[str, Any]]:
        """Get locally stored conversations"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                if include_synced:
                    cursor.execute('''
                        SELECT id, user_message, ai_response, persona_id, timestamp, synced
                        FROM local_conversations 
                        WHERE user_id = ?
                        ORDER BY timestamp DESC 
                        LIMIT ?
                    ''', (self.user_id, limit))
                else:
                    cursor.execute('''
                        SELECT id, user_message, ai_response, persona_id, timestamp, synced
                        FROM local_conversations 
                        WHERE user_id = ? AND synced = FALSE
                        ORDER BY timestamp DESC 
                        LIMIT ?
                    ''', (self.user_id, limit))
                
                conversations = []
                for row in cursor.fetchall():
                    conversations.append({
                        'id': row[0],
                        'user_message': row[1],
                        'ai_response': row[2],
                        'persona_id': row[3],
                        'timestamp': row[4],
                        'synced': bool(row[5])
                    })
                
                return conversations
                
        except Exception as e:
            logger.error(f"❌ Failed to get local conversations: {e}")
            return []
    
    def get_pending_actions(self, limit: int = None) -> List[OfflineAction]:
        """Get actions pending sync"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                query = '''
                    SELECT id, action_type, data, timestamp, user_id, status, retry_count, error_message
                    FROM offline_actions 
                    WHERE user_id = ? AND status IN ('pending', 'failed')
                    ORDER BY timestamp ASC
                '''
                params = [self.user_id]
                
                if limit:
                    query += " LIMIT ?"
                    params.append(limit)
                
                cursor.execute(query, params)
                
                actions = []
                for row in cursor.fetchall():
                    actions.append(OfflineAction(
                        id=row[0],
                        action_type=row[1],
                        data=json.loads(row[2]),
                        timestamp=row[3],
                        user_id=row[4],
                        status=row[5],
                        retry_count=row[6],
                        error_message=row[7]
                    ))
                
                return actions
                
        except Exception as e:
            logger.error(f"❌ Failed to get pending actions: {e}")
            return []
    
    def update_action_status(self, action_id: str, status: SyncStatus, 
                           error_message: str = None, increment_retry: bool = False):
        """Update the status of an offline action"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                if increment_retry:
                    cursor.execute('''
                        UPDATE offline_actions 
                        SET status = ?, error_message = ?, retry_count = retry_count + 1
                        WHERE id = ?
                    ''', (status.value, error_message, action_id))
                else:
                    cursor.execute('''
                        UPDATE offline_actions 
                        SET status = ?, error_message = ?
                        WHERE id = ?
                    ''', (status.value, error_message, action_id))
                
                conn.commit()
                
        except Exception as e:
            logger.error(f"❌ Failed to update action status: {e}")
    
    def mark_conversation_synced(self, conversation_id: str):
        """Mark a conversation as synced"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE local_conversations 
                    SET synced = TRUE 
                    WHERE id = ?
                ''', (conversation_id,))
                conn.commit()
                
        except Exception as e:
            logger.error(f"❌ Failed to mark conversation as synced: {e}")
    
    async def sync_when_online(self, api_client) -> Dict[str, Any]:
        """Sync all pending actions when connection is restored"""
        if self.is_syncing:
            return {"error": "Sync already in progress"}
        
        with self.sync_lock:
            self.is_syncing = True
        
        try:
            sync_stats = {
                "started_at": datetime.now().isoformat(),
                "actions_processed": 0,
                "actions_successful": 0,
                "actions_failed": 0,
                "conversations_synced": 0,
                "errors": []
            }
            
            # Get pending actions
            pending_actions = self.get_pending_actions(self.batch_size)
            
            if self.on_sync_progress:
                self.on_sync_progress(0, len(pending_actions), "Starting sync...")
            
            # Process actions in batches
            for i, action in enumerate(pending_actions):
                try:
                    # Skip if too many retries
                    if action.retry_count >= self.max_retries:
                        self.update_action_status(
                            action.id, 
                            SyncStatus.FAILED, 
                            f"Max retries exceeded ({self.max_retries})"
                        )
                        sync_stats["actions_failed"] += 1
                        continue
                    
                    # Update status to in progress
                    self.update_action_status(action.id, SyncStatus.IN_PROGRESS)
                    
                    # Process based on action type
                    result = await self._process_sync_action(action, api_client)
                    
                    if result.get("success"):
                        self.update_action_status(action.id, SyncStatus.COMPLETED)
                        sync_stats["actions_successful"] += 1
                    else:
                        error_msg = result.get("error", "Unknown sync error")
                        self.update_action_status(
                            action.id, 
                            SyncStatus.FAILED, 
                            error_msg, 
                            increment_retry=True
                        )
                        sync_stats["actions_failed"] += 1
                        sync_stats["errors"].append(f"Action {action.id}: {error_msg}")
                    
                    sync_stats["actions_processed"] += 1
                    
                    if self.on_sync_progress:
                        self.on_sync_progress(
                            i + 1, 
                            len(pending_actions), 
                            f"Processed {action.action_type}"
                        )
                    
                    # Add small delay to avoid overwhelming server
                    await asyncio.sleep(0.1)
                    
                except Exception as e:
                    error_msg = f"Sync error: {str(e)}"
                    self.update_action_status(
                        action.id, 
                        SyncStatus.FAILED, 
                        error_msg, 
                        increment_retry=True
                    )
                    sync_stats["actions_failed"] += 1
                    sync_stats["errors"].append(f"Action {action.id}: {error_msg}")
                    logger.error(f"❌ Failed to sync action {action.id}: {e}")
            
            # Sync local conversations
            await self._sync_local_conversations(api_client, sync_stats)
            
            sync_stats["completed_at"] = datetime.now().isoformat()
            
            if self.on_sync_complete:
                self.on_sync_complete(sync_stats)
            
            logger.info(f"✅ Sync completed: {sync_stats}")
            return sync_stats
            
        except Exception as e:
            error_msg = f"Sync failed: {str(e)}"
            logger.error(f"❌ {error_msg}")
            
            if self.on_sync_error:
                self.on_sync_error(error_msg)
            
            return {"error": error_msg}
        
        finally:
            with self.sync_lock:
                self.is_syncing = False
    
    async def _process_sync_action(self, action: OfflineAction, api_client) -> Dict[str, Any]:
        """Process a single sync action"""
        try:
            if action.action_type == "chat":
                return await api_client.send_chat_message(action.data)
            elif action.action_type == "voice":
                return await api_client.send_voice_message(action.data)
            elif action.action_type == "memory_search":
                return await api_client.search_memory(action.data)
            else:
                return {"error": f"Unknown action type: {action.action_type}"}
                
        except Exception as e:
            return {"error": str(e)}
    
    async def _sync_local_conversations(self, api_client, sync_stats: Dict[str, Any]):
        """Sync locally stored conversations to server"""
        try:
            unsynced_conversations = self.get_local_conversations(
                limit=50, 
                include_synced=False
            )
            
            for conv in unsynced_conversations:
                try:
                    # Upload conversation to server
                    result = await api_client.upload_conversation({
                        'user_message': conv['user_message'],
                        'ai_response': conv['ai_response'],
                        'persona_id': conv['persona_id'],
                        'timestamp': conv['timestamp']
                    })
                    
                    if result.get("success"):
                        self.mark_conversation_synced(conv['id'])
                        sync_stats["conversations_synced"] += 1
                    else:
                        error_msg = result.get("error", "Failed to sync conversation")
                        sync_stats["errors"].append(f"Conversation {conv['id']}: {error_msg}")
                        
                except Exception as e:
                    error_msg = f"Failed to sync conversation {conv['id']}: {str(e)}"
                    sync_stats["errors"].append(error_msg)
                    logger.error(f"❌ {error_msg}")
            
        except Exception as e:
            logger.error(f"❌ Failed to sync local conversations: {e}")
    
    def get_sync_statistics(self) -> Dict[str, Any]:
        """Get offline sync statistics"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Count actions by status
                cursor.execute('''
                    SELECT status, COUNT(*) 
                    FROM offline_actions 
                    WHERE user_id = ?
                    GROUP BY status
                ''', (self.user_id,))
                
                action_stats = {row[0]: row[1] for row in cursor.fetchall()}
                
                # Count conversations
                cursor.execute('''
                    SELECT 
                        COUNT(*) as total,
                        SUM(CASE WHEN synced = TRUE THEN 1 ELSE 0 END) as synced,
                        SUM(CASE WHEN synced = FALSE THEN 1 ELSE 0 END) as unsynced
                    FROM local_conversations 
                    WHERE user_id = ?
                ''', (self.user_id,))
                
                conv_row = cursor.fetchone()
                conversation_stats = {
                    'total': conv_row[0] or 0,
                    'synced': conv_row[1] or 0,
                    'unsynced': conv_row[2] or 0
                }
                
                # Get last sync info
                cursor.execute('''
                    SELECT value 
                    FROM sync_metadata 
                    WHERE key = 'last_sync_timestamp'
                ''')
                
                last_sync_row = cursor.fetchone()
                last_sync = last_sync_row[0] if last_sync_row else None
                
                return {
                    "user_id": self.user_id,
                    "actions": action_stats,
                    "conversations": conversation_stats,
                    "last_sync": last_sync,
                    "is_syncing": self.is_syncing,
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"❌ Failed to get sync statistics: {e}")
            return {"error": str(e)}
    
    def cleanup_old_data(self, days_to_keep: int = 30):
        """Clean up old synced data"""
        try:
            cutoff_time = time.time() - (days_to_keep * 24 * 60 * 60)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Remove old completed actions
                cursor.execute('''
                    DELETE FROM offline_actions 
                    WHERE timestamp < ? AND status = 'completed'
                ''', (cutoff_time,))
                
                # Remove old synced conversations
                cursor.execute('''
                    DELETE FROM local_conversations 
                    WHERE timestamp < ? AND synced = TRUE
                ''', (cutoff_time,))
                
                conn.commit()
                
                logger.info(f"✅ Cleaned up data older than {days_to_keep} days")
                
        except Exception as e:
            logger.error(f"❌ Failed to cleanup old data: {e}")

# Example usage with React Native integration
class MobileApiClient:
    """Example API client for React Native integration"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url
    
    async def send_chat_message(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Send chat message to server"""
        # This would use actual HTTP client in React Native
        return {"success": True, "response": "Chat message synced"}
    
    async def send_voice_message(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Send voice message to server"""
        return {"success": True, "response": "Voice message synced"}
    
    async def search_memory(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Search memory on server"""
        return {"success": True, "results": []}
    
    async def upload_conversation(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Upload conversation to server"""
        return {"success": True, "conversation_id": "synced_conv_123"}

# Example React Native integration functions
def setup_mobile_sync_callbacks(sync_manager: OfflineSyncManager):
    """Setup callbacks for React Native progress updates"""
    
    def on_sync_progress(current: int, total: int, message: str):
        # In React Native, this would update UI progress indicators
        progress_percent = (current / total) * 100 if total > 0 else 0
        print(f"Sync Progress: {progress_percent:.1f}% - {message}")
    
    def on_sync_complete(stats: Dict[str, Any]):
        # In React Native, this would show completion notification
        print(f"Sync Complete: {stats['actions_successful']} successful, {stats['actions_failed']} failed")
    
    def on_sync_error(error: str):
        # In React Native, this would show error notification
        print(f"Sync Error: {error}")
    
    sync_manager.on_sync_progress = on_sync_progress
    sync_manager.on_sync_complete = on_sync_complete
    sync_manager.on_sync_error = on_sync_error
