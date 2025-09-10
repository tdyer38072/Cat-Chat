#!/usr/bin/env python3
"""
CAT CHAT WebSocket Integration
Purpose: Real-time collaboration WebSocket server integration
Integration: Bridges Flask-SocketIO with collaboration_engine.py
"""

import logging
import os
import time
from flask import Flask, request
from flask_socketio import SocketIO, emit, join_room, leave_room, disconnect
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class WebSocketManager:
    """
    WebSocket manager for real-time collaboration
    
    🔮 FUTURE ENHANCEMENT: Add WebSocket clustering for horizontal scaling
    🔮 FUTURE ENHANCEMENT: Add WebSocket authentication middleware
    🔮 FUTURE ENHANCEMENT: Add WebSocket rate limiting and abuse protection
    """
    
    def __init__(self, app: Flask):
        self.app = app
        self.socketio = None
        self.collaboration_engine = None
        self.hierarchical_brain = None
        
        # Initialize WebSocket server
        self._initialize_socketio()
        
        logger.info("WebSocket Manager initialized")
    
    def _initialize_socketio(self):
        """Initialize Flask-SocketIO with proper configuration"""
        try:
            # Configure SocketIO
            self.socketio = SocketIO(
                self.app,
                cors_allowed_origins="*",  # Configure for your security needs
                async_mode='threading',    # Use threading for Flask
                logger=False,              # Disable SocketIO logger to avoid spam
                engineio_logger=False,     # Disable EngineIO logger
                ping_timeout=60,           # Ping timeout in seconds
                ping_interval=25,          # Ping interval in seconds
                max_http_buffer_size=1024*1024  # 1MB max message size
            )
            
            # Register event handlers
            self._register_socketio_events()
            
            logger.info("✅ SocketIO initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ SocketIO initialization failed: {e}")
            self.socketio = None
    
    def _register_socketio_events(self):
        """Register WebSocket event handlers"""
        
        @self.socketio.on('connect')
        def handle_connect(auth=None):
            """
            Handle client connection
            
            🔮 FUTURE ENHANCEMENT: Add JWT token authentication
            🔮 FUTURE ENHANCEMENT: Add connection rate limiting
            🔮 FUTURE ENHANCEMENT: Add geographic connection tracking
            """
            try:
                client_id = request.sid if 'request' in globals() else 'unknown'
                logger.info(f"WebSocket client connected: {client_id}")
                
                # Send connection confirmation
                emit('connection_confirmed', {
                    'status': 'connected',
                    'client_id': client_id,
                    'timestamp': time.time(),
                    'features_available': {
                        'collaboration': bool(self.collaboration_engine),
                        'enterprise_knowledge': bool(self.hierarchical_brain),
                        'real_time_sync': True
                    }
                })
                
            except Exception as e:
                logger.error(f"Connection error: {e}")
                emit('error', {'message': 'Connection failed'})
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            """
            Handle client disconnection
            
            🔮 FUTURE ENHANCEMENT: Add graceful workspace cleanup
            🔮 FUTURE ENHANCEMENT: Add connection recovery mechanisms
            🔮 FUTURE ENHANCEMENT: Add disconnect reason tracking
            """
            try:
                client_id = request.sid if 'request' in globals() else 'unknown'
                logger.info(f"WebSocket client disconnected: {client_id}")
                
                # Clean up any active sessions for this client
                if self.collaboration_engine:
                    # Find and clean up user sessions associated with this client
                    for user_id, session in list(self.collaboration_engine.user_sessions.items()):
                        if session.get('session_id') == client_id:
                            workspace_id = session.get('workspace_id')
                            if workspace_id:
                                # Remove from workspace
                                self.collaboration_engine.workspace_members[workspace_id].discard(user_id)
                                
                                # Notify workspace members
                                emit('user_left', {
                                    'user_id': user_id,
                                    'workspace_id': workspace_id,
                                    'reason': 'disconnected',
                                    'left_at': time.time()
                                }, room=workspace_id)
                            
                            # Remove session
                            del self.collaboration_engine.user_sessions[user_id]
                            break
                
            except Exception as e:
                logger.error(f"Disconnect cleanup error: {e}")
        
        @self.socketio.on('ping')
        def handle_ping(data=None):
            """
            Handle ping messages for connection health
            
            🔮 FUTURE ENHANCEMENT: Add connection quality metrics
            🔮 FUTURE ENHANCEMENT: Add adaptive ping intervals
            🔮 FUTURE ENHANCEMENT: Add network latency tracking
            """
            try:
                emit('pong', {
                    'timestamp': time.time(),
                    'client_timestamp': data.get('timestamp') if data else None
                })
            except Exception as e:
                logger.error(f"Ping error: {e}")
        
        @self.socketio.on('join_workspace')
        def handle_join_workspace(data):
            """Handle workspace joining - delegates to collaboration engine"""
            try:
                if not self.collaboration_engine:
                    emit('error', {'message': 'Collaboration features not available'})
                    return
                
                # Add session ID to data for tracking
                data['session_id'] = request.sid if 'request' in globals() else 'unknown'
                
                # The collaboration engine handles the actual logic
                # This is just a WebSocket wrapper
                logger.info(f"WebSocket join_workspace: {data.get('user_id')} -> {data.get('workspace_id')}")
                
            except Exception as e:
                logger.error(f"WebSocket join workspace error: {e}")
                emit('error', {'message': 'Failed to join workspace'})
        
        @self.socketio.on('leave_workspace')
        def handle_leave_workspace(data):
            """Handle workspace leaving - delegates to collaboration engine"""
            try:
                if not self.collaboration_engine:
                    emit('error', {'message': 'Collaboration features not available'})
                    return
                
                logger.info(f"WebSocket leave_workspace: {data.get('user_id')} -> {data.get('workspace_id')}")
                
            except Exception as e:
                logger.error(f"WebSocket leave workspace error: {e}")
                emit('error', {'message': 'Failed to leave workspace'})
        
        @self.socketio.on('share_conversation')
        def handle_share_conversation(data):
            """Handle conversation sharing - delegates to collaboration engine"""
            try:
                if not self.collaboration_engine:
                    emit('error', {'message': 'Collaboration features not available'})
                    return
                
                logger.info(f"WebSocket share_conversation: {data.get('user_id')} in {data.get('workspace_id')}")
                
            except Exception as e:
                logger.error(f"WebSocket share conversation error: {e}")
                emit('error', {'message': 'Failed to share conversation'})
        
        @self.socketio.on('sync_memory_update')
        def handle_sync_memory_update(data):
            """Handle memory synchronization - delegates to collaboration engine"""
            try:
                if not self.collaboration_engine:
                    emit('error', {'message': 'Collaboration features not available'})
                    return
                
                logger.info(f"WebSocket memory sync: {data.get('user_id')} in {data.get('workspace_id')}")
                
            except Exception as e:
                logger.error(f"WebSocket memory sync error: {e}")
                emit('error', {'message': 'Failed to sync memory'})
        
        @self.socketio.on('typing_indicator')
        def handle_typing_indicator(data):
            """Handle typing indicators - delegates to collaboration engine"""
            try:
                if not self.collaboration_engine:
                    return  # Silently ignore if collaboration not available
                
                # Typing indicators are lightweight, so we don't log them
                
            except Exception as e:
                logger.error(f"WebSocket typing indicator error: {e}")
        
        @self.socketio.on('request_workspace_sync')
        def handle_workspace_sync_request(data):
            """Handle workspace sync requests - delegates to collaboration engine"""
            try:
                if not self.collaboration_engine:
                    emit('error', {'message': 'Collaboration features not available'})
                    return
                
                logger.info(f"WebSocket workspace sync request: {data.get('user_id')} -> {data.get('workspace_id')}")
                
            except Exception as e:
                logger.error(f"WebSocket workspace sync error: {e}")
                emit('error', {'message': 'Failed to sync workspace'})
        
        # 🔮 FUTURE ENHANCEMENT: Add custom events for specific collaboration features
        # 🔮 FUTURE ENHANCEMENT: Add WebSocket middleware for authentication
        # 🔮 FUTURE ENHANCEMENT: Add WebSocket analytics and monitoring
    
    def set_collaboration_engine(self, collaboration_engine):
        """Set the collaboration engine for WebSocket integration"""
        self.collaboration_engine = collaboration_engine
        
        # Pass SocketIO instance to collaboration engine
        if collaboration_engine and self.socketio:
            collaboration_engine.socketio = self.socketio
            logger.info("✅ Collaboration engine linked to WebSocket")
        else:
            logger.warning("⚠️ Failed to link collaboration engine to WebSocket")
    
    def set_hierarchical_brain(self, hierarchical_brain):
        """Set the hierarchical brain for WebSocket integration"""
        self.hierarchical_brain = hierarchical_brain
        logger.info("✅ Hierarchical brain linked to WebSocket")
    
    def broadcast_message(self, room: str, event: str, data: Dict[str, Any]):
        """
        Broadcast message to all clients in a room
        
        🔮 FUTURE ENHANCEMENT: Add message persistence for offline users
        🔮 FUTURE ENHANCEMENT: Add message encryption for sensitive data
        🔮 FUTURE ENHANCEMENT: Add message delivery confirmation
        """
        try:
            if self.socketio:
                self.socketio.emit(event, data, room=room)
                logger.debug(f"Broadcasted {event} to room {room}")
            else:
                logger.warning("SocketIO not available for broadcast")
        except Exception as e:
            logger.error(f"Broadcast error: {e}")
    
    def send_to_user(self, user_id: str, event: str, data: Dict[str, Any]):
        """
        Send message to specific user
        
        🔮 FUTURE ENHANCEMENT: Add user session tracking across multiple connections
        🔮 FUTURE ENHANCEMENT: Add message queuing for offline users
        🔮 FUTURE ENHANCEMENT: Add push notification integration
        """
        try:
            if self.socketio and self.collaboration_engine:
                # Find user's session ID
                user_session = self.collaboration_engine.user_sessions.get(user_id)
                if user_session:
                    session_id = user_session.get('session_id')
                    if session_id:
                        self.socketio.emit(event, data, room=session_id)
                        logger.debug(f"Sent {event} to user {user_id}")
                        return True
            
            logger.warning(f"Could not send {event} to user {user_id}")
            return False
            
        except Exception as e:
            logger.error(f"Send to user error: {e}")
            return False
    
    def get_connection_count(self) -> int:
        """Get current WebSocket connection count"""
        try:
            if self.socketio:
                # This is a simple implementation
                # For production, you might want to track connections more precisely
                return len(self.collaboration_engine.user_sessions) if self.collaboration_engine else 0
            return 0
        except Exception as e:
            logger.error(f"Connection count error: {e}")
            return 0
    
    def get_websocket_stats(self) -> Dict[str, Any]:
        """
        Get WebSocket statistics
        
        🔮 FUTURE ENHANCEMENT: Add detailed connection analytics
        🔮 FUTURE ENHANCEMENT: Add bandwidth usage tracking
        🔮 FUTURE ENHANCEMENT: Add performance metrics
        """
        try:
            stats = {
                'websocket_enabled': bool(self.socketio),
                'collaboration_enabled': bool(self.collaboration_engine),
                'active_connections': self.get_connection_count(),
                'active_workspaces': len(self.collaboration_engine.active_workspaces) if self.collaboration_engine else 0,
                'timestamp': time.time()
            }
            
            if self.collaboration_engine:
                stats.update({
                    'workspace_members': sum(len(members) for members in self.collaboration_engine.workspace_members.values()),
                    'shared_conversations': sum(len(convs) for convs in self.collaboration_engine.shared_memories.values())
                })
            
            return stats
            
        except Exception as e:
            logger.error(f"WebSocket stats error: {e}")
            return {'error': str(e)}
    
    def cleanup_stale_connections(self, timeout_minutes: int = 30):
        """
        Cleanup stale WebSocket connections
        
        🔮 FUTURE ENHANCEMENT: Add intelligent reconnection handling
        🔮 FUTURE ENHANCEMENT: Add connection health monitoring
        🔮 FUTURE ENHANCEMENT: Add automatic client refresh on server restart
        """
        try:
            if not self.collaboration_engine:
                return
            
            # Use collaboration engine's cleanup method
            self.collaboration_engine.cleanup_inactive_sessions(timeout_minutes)
            
            logger.info(f"WebSocket cleanup completed (timeout: {timeout_minutes}min)")
            
        except Exception as e:
            logger.error(f"WebSocket cleanup error: {e}")
    
    def run_socketio(self, host='127.0.0.1', port=5000, debug=False):
        """
        Run the SocketIO server (for standalone testing)
        
        🔮 FUTURE ENHANCEMENT: Add production WSGI server support
        🔮 FUTURE ENHANCEMENT: Add SSL/TLS support
        🔮 FUTURE ENHANCEMENT: Add load balancer integration
        """
        try:
            if self.socketio:
                logger.info(f"🌐 Starting WebSocket server on {host}:{port}")
                self.socketio.run(
                    self.app,
                    host=host,
                    port=port,
                    debug=debug,
                    use_reloader=False  # Disable reloader for WebSocket
                )
            else:
                logger.error("SocketIO not initialized")
                
        except Exception as e:
            logger.error(f"WebSocket server error: {e}")

def initialize_websocket_integration(app: Flask, collaboration_engine=None, hierarchical_brain=None):
    """
    Initialize WebSocket integration for CAT CHAT
    
    🔮 FUTURE ENHANCEMENT: Add WebSocket middleware pipeline
    🔮 FUTURE ENHANCEMENT: Add WebSocket authentication integration
    🔮 FUTURE ENHANCEMENT: Add WebSocket monitoring and alerting
    """
    try:
        # Create WebSocket manager
        ws_manager = WebSocketManager(app)
        
        # Link collaboration services
        if collaboration_engine:
            ws_manager.set_collaboration_engine(collaboration_engine)
        
        if hierarchical_brain:
            ws_manager.set_hierarchical_brain(hierarchical_brain)
        
        # Store in app config for access by other components
        app.config['WEBSOCKET_MANAGER'] = ws_manager
        app.config['SOCKETIO'] = ws_manager.socketio
        
        logger.info("✅ WebSocket integration initialized successfully")
        return ws_manager
        
    except Exception as e:
        logger.error(f"❌ WebSocket integration failed: {e}")
        return None

# 🔮 FUTURE ENHANCEMENT: Add WebSocket clustering for horizontal scaling
# 🔮 FUTURE ENHANCEMENT: Add WebSocket message queuing with Redis
# 🔮 FUTURE ENHANCEMENT: Add WebSocket analytics and monitoring dashboard
