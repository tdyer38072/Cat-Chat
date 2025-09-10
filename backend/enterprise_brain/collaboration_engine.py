#!/usr/bin/env python3
"""
CAT CHAT Collaboration Engine
Purpose: Real-time collaboration with WebSocket integration
Integration: Works with hierarchical brain for shared workspaces
"""

import json
import time
import logging
import asyncio
import threading
from typing import Dict, List, Any, Optional, Set
from datetime import datetime
from collections import defaultdict
from flask_socketio import SocketIO, emit, join_room, leave_room

logger = logging.getLogger(__name__)

class CollaborationEngine:
    """
    Real-time collaboration engine for enterprise workspaces
    
    🔮 FUTURE ENHANCEMENT: Add video/voice collaboration features
    🔮 FUTURE ENHANCEMENT: Implement conflict resolution for simultaneous edits
    🔮 FUTURE ENHANCEMENT: Add presence indicators and typing notifications
    🔮 FUTURE ENHANCEMENT: Add mobile app sync for on-the-go collaboration
    """
    
    def __init__(self, socketio: SocketIO, hierarchical_brain=None):
        self.socketio = socketio
        self.hierarchical_brain = hierarchical_brain
        
        # Active workspace management
        self.active_workspaces: Dict[str, Dict] = {}
        self.user_sessions: Dict[str, Dict] = {}
        self.workspace_members: Dict[str, Set[str]] = defaultdict(set)
        
        # Collaboration state
        self.shared_memories: Dict[str, List[Dict]] = defaultdict(list)
        self.typing_indicators: Dict[str, Dict] = defaultdict(dict)
        
        # Thread safety
        self.lock = threading.RLock()
        
        # Register WebSocket event handlers
        self._register_socket_handlers()
        
        logger.info("Collaboration Engine initialized")
    
    def _register_socket_handlers(self):
        """Register WebSocket event handlers for real-time collaboration"""
        
        @self.socketio.on('join_workspace')
        def handle_join_workspace(data):
            """
            Handle user joining a collaborative workspace
            
            🔮 FUTURE ENHANCEMENT: Add workspace permission validation
            🔮 FUTURE ENHANCEMENT: Add automatic workspace creation
            🔮 FUTURE ENHANCEMENT: Add workspace invitation system
            """
            try:
                user_id = data.get('user_id')
                workspace_id = data.get('workspace_id')
                user_email = data.get('user_email', 'unknown')
                
                if not user_id or not workspace_id:
                    emit('error', {'message': 'Missing user_id or workspace_id'})
                    return
                
                # Validate user access through hierarchical brain
                if self.hierarchical_brain:
                    user_role = self.hierarchical_brain.get_user_role(user_id)
                    if not user_role:
                        emit('error', {'message': 'User not authorized for enterprise features'})
                        return
                
                # Join workspace room
                join_room(workspace_id)
                
                # Track user session
                self.user_sessions[user_id] = {
                    'workspace_id': workspace_id,
                    'user_email': user_email,
                    'joined_at': time.time(),
                    'session_id': data.get('session_id'),
                    'last_activity': time.time()
                }
                
                # Add to workspace members
                with self.lock:
                    self.workspace_members[workspace_id].add(user_id)
                    
                    # Initialize workspace if new
                    if workspace_id not in self.active_workspaces:
                        self.active_workspaces[workspace_id] = {
                            'created_at': time.time(),
                            'members': [],
                            'shared_context': {},
                            'conversation_history': []
                        }
                
                # Notify others in workspace
                self.socketio.emit('user_joined', {
                    'user_id': user_id,
                    'user_email': user_email,
                    'workspace_id': workspace_id,
                    'joined_at': time.time()
                }, room=workspace_id)
                
                # Send current workspace state to joining user
                workspace_state = self._get_workspace_state(workspace_id)
                emit('workspace_state', workspace_state)
                
                logger.info(f"User {user_email} joined workspace {workspace_id}")
                
            except Exception as e:
                logger.error(f"Join workspace error: {e}")
                emit('error', {'message': 'Failed to join workspace'})
        
        @self.socketio.on('leave_workspace')
        def handle_leave_workspace(data):
            """Handle user leaving workspace"""
            try:
                user_id = data.get('user_id')
                workspace_id = data.get('workspace_id')
                
                if user_id in self.user_sessions:
                    workspace_id = workspace_id or self.user_sessions[user_id].get('workspace_id')
                    
                    # Leave room
                    leave_room(workspace_id)
                    
                    # Remove from tracking
                    with self.lock:
                        self.workspace_members[workspace_id].discard(user_id)
                        del self.user_sessions[user_id]
                    
                    # Notify others
                    self.socketio.emit('user_left', {
                        'user_id': user_id,
                        'workspace_id': workspace_id,
                        'left_at': time.time()
                    }, room=workspace_id)
                    
                    logger.info(f"User {user_id} left workspace {workspace_id}")
                
            except Exception as e:
                logger.error(f"Leave workspace error: {e}")
        
        @self.socketio.on('share_conversation')
        def handle_share_conversation(data):
            """
            Handle sharing conversation in workspace
            
            🔮 FUTURE ENHANCEMENT: Add conversation branching and merging
            🔮 FUTURE ENHANCEMENT: Add conversation threading
            🔮 FUTURE ENHANCEMENT: Add conversation summarization
            """
            try:
                user_id = data.get('user_id')
                workspace_id = data.get('workspace_id')
                conversation = data.get('conversation', {})
                
                if not self._is_user_in_workspace(user_id, workspace_id):
                    emit('error', {'message': 'User not in workspace'})
                    return
                
                # Add to shared memory
                conversation_entry = {
                    'id': f"conv_{int(time.time())}_{user_id}",
                    'user_id': user_id,
                    'user_message': conversation.get('user_message', ''),
                    'ai_response': conversation.get('ai_response', ''),
                    'persona_id': conversation.get('persona_id', 'default'),
                    'timestamp': time.time(),
                    'workspace_id': workspace_id
                }
                
                with self.lock:
                    self.shared_memories[workspace_id].append(conversation_entry)
                    # Keep only last 100 conversations per workspace
                    self.shared_memories[workspace_id] = self.shared_memories[workspace_id][-100:]
                
                # Add to hierarchical brain if available
                if self.hierarchical_brain:
                    self.hierarchical_brain.add_knowledge(
                        content=f"Q: {conversation.get('user_message', '')}\\nA: {conversation.get('ai_response', '')}",
                        author_id=user_id,
                        department=workspace_id,  # Use workspace as department for now
                        tags=['shared_conversation', 'collaborative']
                    )
                
                # Broadcast to workspace
                self.socketio.emit('conversation_shared', conversation_entry, room=workspace_id)
                
                logger.info(f"Conversation shared in workspace {workspace_id} by {user_id}")
                
            except Exception as e:
                logger.error(f"Share conversation error: {e}")
                emit('error', {'message': 'Failed to share conversation'})
        
        @self.socketio.on('sync_memory_update')
        def handle_sync_memory_update(data):
            """
            Handle real-time memory synchronization
            
            🔮 FUTURE ENHANCEMENT: Add intelligent merge conflict resolution
            🔮 FUTURE ENHANCEMENT: Add real-time collaborative editing like Google Docs
            🔮 FUTURE ENHANCEMENT: Add version history with branching/merging
            """
            try:
                user_id = data.get('user_id')
                workspace_id = data.get('workspace_id')
                memory_update = data.get('memory_update', {})
                
                if not self._is_user_in_workspace(user_id, workspace_id):
                    emit('error', {'message': 'User not in workspace'})
                    return
                
                # Process memory update
                update_entry = {
                    'type': 'memory_update',
                    'user_id': user_id,
                    'update': memory_update,
                    'timestamp': time.time()
                }
                
                # Broadcast update to other workspace members
                self.socketio.emit('memory_synchronized', update_entry, room=workspace_id)
                
                # 🔮 FUTURE: Add automatic backup points during collaboration
                # 🔮 FUTURE: Implement undo/redo across multiple users
                
                logger.info(f"Memory update synchronized in workspace {workspace_id}")
                
            except Exception as e:
                logger.error(f"Memory sync error: {e}")
        
        @self.socketio.on('typing_indicator')
        def handle_typing_indicator(data):
            """Handle typing indicators for real-time feedback"""
            try:
                user_id = data.get('user_id')
                workspace_id = data.get('workspace_id')
                is_typing = data.get('is_typing', False)
                
                if not self._is_user_in_workspace(user_id, workspace_id):
                    return
                
                with self.lock:
                    if is_typing:
                        self.typing_indicators[workspace_id][user_id] = time.time()
                    else:
                        self.typing_indicators[workspace_id].pop(user_id, None)
                
                # Broadcast typing status
                self.socketio.emit('typing_update', {
                    'user_id': user_id,
                    'is_typing': is_typing,
                    'workspace_id': workspace_id
                }, room=workspace_id)
                
            except Exception as e:
                logger.error(f"Typing indicator error: {e}")
        
        @self.socketio.on('request_workspace_sync')
        def handle_workspace_sync_request(data):
            """Handle request for full workspace synchronization"""
            try:
                user_id = data.get('user_id')
                workspace_id = data.get('workspace_id')
                
                if not self._is_user_in_workspace(user_id, workspace_id):
                    emit('error', {'message': 'User not in workspace'})
                    return
                
                # Send complete workspace state
                workspace_state = self._get_workspace_state(workspace_id)
                emit('workspace_sync_complete', workspace_state)
                
            except Exception as e:
                logger.error(f"Workspace sync error: {e}")
    
    def _is_user_in_workspace(self, user_id: str, workspace_id: str) -> bool:
        """Check if user is actively in workspace"""
        return (user_id in self.user_sessions and 
                self.user_sessions[user_id].get('workspace_id') == workspace_id)
    
    def _get_workspace_state(self, workspace_id: str) -> Dict:
        """
        Get complete workspace state for synchronization
        
        🔮 FUTURE ENHANCEMENT: Add incremental sync for large workspaces
        🔮 FUTURE ENHANCEMENT: Add compression for large state objects
        🔮 FUTURE ENHANCEMENT: Add state versioning for conflict resolution
        """
        try:
            with self.lock:
                # Get active members
                active_members = []
                for user_id in self.workspace_members[workspace_id]:
                    if user_id in self.user_sessions:
                        session = self.user_sessions[user_id]
                        active_members.append({
                            'user_id': user_id,
                            'user_email': session.get('user_email'),
                            'joined_at': session.get('joined_at'),
                            'last_activity': session.get('last_activity')
                        })
                
                # Get shared conversations
                shared_conversations = self.shared_memories.get(workspace_id, [])
                
                # Get typing indicators
                current_typing = {}
                for user_id, last_typing in self.typing_indicators.get(workspace_id, {}).items():
                    if time.time() - last_typing < 10:  # Active within 10 seconds
                        current_typing[user_id] = True
                
                workspace_state = {
                    'workspace_id': workspace_id,
                    'active_members': active_members,
                    'shared_conversations': shared_conversations[-50:],  # Last 50 conversations
                    'typing_indicators': current_typing,
                    'workspace_info': self.active_workspaces.get(workspace_id, {}),
                    'last_updated': time.time()
                }
                
                # 🔮 FUTURE: Add workspace-specific settings and preferences
                # 🔮 FUTURE: Add collaborative AI session state
                
                return workspace_state
                
        except Exception as e:
            logger.error(f"Get workspace state error: {e}")
            return {}
    
    def create_workspace(self, creator_id: str, workspace_name: str, 
                        department: str = None, members: List[str] = None) -> str:
        """
        Create new collaborative workspace
        
        🔮 FUTURE ENHANCEMENT: Add workspace templates for different use cases
        🔮 FUTURE ENHANCEMENT: Add workspace discovery and recommendation
        🔮 FUTURE ENHANCEMENT: Add workspace governance and moderation
        """
        try:
            workspace_id = f"ws_{int(time.time())}_{creator_id[:8]}"
            
            workspace_config = {
                'id': workspace_id,
                'name': workspace_name,
                'creator_id': creator_id,
                'department': department,
                'created_at': time.time(),
                'members': members or [creator_id],
                'settings': {
                    'auto_save': True,
                    'knowledge_sharing': True,
                    'member_visibility': 'department'  # department, company, custom
                }
            }
            
            with self.lock:
                self.active_workspaces[workspace_id] = workspace_config
                self.workspace_members[workspace_id] = set(members or [creator_id])
            
            # Add workspace creation to hierarchical brain
            if self.hierarchical_brain:
                self.hierarchical_brain.add_knowledge(
                    content=f"Workspace '{workspace_name}' created for {department or 'general'} collaboration",
                    author_id=creator_id,
                    department=department or 'general',
                    tags=['workspace_creation', 'collaboration']
                )
            
            logger.info(f"Workspace {workspace_id} created by {creator_id}")
            return workspace_id
            
        except Exception as e:
            logger.error(f"Workspace creation error: {e}")
            return None
    
    def get_user_workspaces(self, user_id: str) -> List[Dict]:
        """
        Get workspaces accessible to user
        
        🔮 FUTURE ENHANCEMENT: Add workspace search and filtering
        🔮 FUTURE ENHANCEMENT: Add recent workspace tracking
        🔮 FUTURE ENHANCEMENT: Add workspace activity summaries
        """
        try:
            user_workspaces = []
            
            # Check user's role for access control
            user_role = None
            if self.hierarchical_brain:
                user_role = self.hierarchical_brain.get_user_role(user_id)
            
            for workspace_id, workspace in self.active_workspaces.items():
                # Check if user has access
                can_access = False
                
                # Direct member
                if user_id in workspace.get('members', []):
                    can_access = True
                
                # Department access
                elif user_role and workspace.get('department') == user_role.department:
                    can_access = True
                
                # Executive access to all workspaces
                elif user_role and user_role.tier.value >= 4:  # Senior management+
                    can_access = True
                
                if can_access:
                    workspace_info = {
                        'id': workspace_id,
                        'name': workspace.get('name', 'Unnamed Workspace'),
                        'department': workspace.get('department'),
                        'created_at': workspace.get('created_at'),
                        'member_count': len(self.workspace_members[workspace_id]),
                        'active_members': len([uid for uid in self.workspace_members[workspace_id] 
                                             if uid in self.user_sessions]),
                        'last_activity': self._get_workspace_last_activity(workspace_id)
                    }
                    user_workspaces.append(workspace_info)
            
            # Sort by last activity
            user_workspaces.sort(key=lambda x: x.get('last_activity', 0), reverse=True)
            
            return user_workspaces
            
        except Exception as e:
            logger.error(f"Get user workspaces error: {e}")
            return []
    
    def _get_workspace_last_activity(self, workspace_id: str) -> float:
        """Get last activity timestamp for workspace"""
        try:
            last_activity = 0.0
            
            # Check shared conversations
            conversations = self.shared_memories.get(workspace_id, [])
            if conversations:
                last_activity = max(last_activity, conversations[-1].get('timestamp', 0))
            
            # Check user sessions
            for user_id in self.workspace_members[workspace_id]:
                if user_id in self.user_sessions:
                    session_activity = self.user_sessions[user_id].get('last_activity', 0)
                    last_activity = max(last_activity, session_activity)
            
            return last_activity
            
        except Exception as e:
            logger.error(f"Get workspace activity error: {e}")
            return 0.0
    
    def get_collaboration_analytics(self, requesting_user_id: str) -> Dict:
        """
        Get collaboration analytics for authorized users
        
        🔮 FUTURE ENHANCEMENT: Add collaboration effectiveness metrics
        🔮 FUTURE ENHANCEMENT: Add team productivity insights
        🔮 FUTURE ENHANCEMENT: Add knowledge sharing impact analysis
        """
        try:
            # Check authorization
            user_tier = None
            if self.hierarchical_brain:
                user_role = self.hierarchical_brain.get_user_role(requesting_user_id)
                user_tier = user_role.tier.value if user_role else 1
            
            analytics = {
                'total_workspaces': len(self.active_workspaces),
                'active_sessions': len(self.user_sessions),
                'workspace_activity': {},
                'collaboration_stats': {}
            }
            
            # Basic workspace analytics
            for workspace_id in self.active_workspaces:
                analytics['workspace_activity'][workspace_id] = {
                    'member_count': len(self.workspace_members[workspace_id]),
                    'conversation_count': len(self.shared_memories.get(workspace_id, [])),
                    'last_activity': self._get_workspace_last_activity(workspace_id)
                }
            
            # Management+ analytics
            if user_tier and user_tier >= 3:
                analytics['collaboration_stats'] = {
                    'daily_active_users': self._get_daily_active_users(),
                    'knowledge_sharing_volume': self._get_knowledge_sharing_volume(),
                    'cross_department_collaboration': self._get_cross_department_stats()
                }
            
            # 🔮 FUTURE: Add predictive collaboration insights
            # 🔮 FUTURE: Add team effectiveness scoring
            
            return analytics
            
        except Exception as e:
            logger.error(f"Collaboration analytics error: {e}")
            return {}
    
    def _get_daily_active_users(self) -> int:
        """Get count of users active today"""
        today_start = time.time() - 86400  # 24 hours ago
        active_users = set()
        
        for user_id, session in self.user_sessions.items():
            if session.get('last_activity', 0) > today_start:
                active_users.add(user_id)
        
        return len(active_users)
    
    def _get_knowledge_sharing_volume(self) -> Dict:
        """Get knowledge sharing volume metrics"""
        today_start = time.time() - 86400
        
        volume = {
            'conversations_shared_today': 0,
            'total_shared_conversations': 0,
            'most_active_workspace': None
        }
        
        workspace_activity = defaultdict(int)
        
        for workspace_id, conversations in self.shared_memories.items():
            total_count = len(conversations)
            today_count = len([c for c in conversations if c.get('timestamp', 0) > today_start])
            
            volume['total_shared_conversations'] += total_count
            volume['conversations_shared_today'] += today_count
            workspace_activity[workspace_id] = total_count
        
        if workspace_activity:
            most_active = max(workspace_activity.items(), key=lambda x: x[1])
            volume['most_active_workspace'] = {
                'workspace_id': most_active[0],
                'conversation_count': most_active[1]
            }
        
        return volume
    
    def _get_cross_department_stats(self) -> Dict:
        """Get cross-department collaboration statistics"""
        stats = {
            'cross_department_workspaces': 0,
            'department_collaboration_matrix': defaultdict(lambda: defaultdict(int))
        }
        
        if not self.hierarchical_brain:
            return stats
        
        for workspace_id, workspace in self.active_workspaces.items():
            # Get departments of workspace members
            member_departments = set()
            for user_id in self.workspace_members[workspace_id]:
                user_role = self.hierarchical_brain.get_user_role(user_id)
                if user_role:
                    member_departments.add(user_role.department)
            
            # Cross-department workspace
            if len(member_departments) > 1:
                stats['cross_department_workspaces'] += 1
                
                # Update collaboration matrix
                departments = list(member_departments)
                for i, dept1 in enumerate(departments):
                    for dept2 in departments[i+1:]:
                        stats['department_collaboration_matrix'][dept1][dept2] += 1
                        stats['department_collaboration_matrix'][dept2][dept1] += 1
        
        return stats
    
    def cleanup_inactive_sessions(self, timeout_minutes: int = 30):
        """
        Cleanup inactive user sessions
        
        🔮 FUTURE ENHANCEMENT: Add graceful session migration for reconnects
        🔮 FUTURE ENHANCEMENT: Add session persistence across server restarts
        🔮 FUTURE ENHANCEMENT: Add automatic workspace archiving
        """
        try:
            timeout_seconds = timeout_minutes * 60
            cutoff_time = time.time() - timeout_seconds
            
            inactive_users = []
            
            for user_id, session in self.user_sessions.items():
                if session.get('last_activity', 0) < cutoff_time:
                    inactive_users.append(user_id)
            
            # Remove inactive sessions
            for user_id in inactive_users:
                session = self.user_sessions.get(user_id, {})
                workspace_id = session.get('workspace_id')
                
                if workspace_id:
                    # Remove from workspace
                    with self.lock:
                        self.workspace_members[workspace_id].discard(user_id)
                    
                    # Notify workspace
                    self.socketio.emit('user_left', {
                        'user_id': user_id,
                        'workspace_id': workspace_id,
                        'reason': 'inactive',
                        'left_at': time.time()
                    }, room=workspace_id)
                
                # Remove session
                del self.user_sessions[user_id]
            
            if inactive_users:
                logger.info(f"Cleaned up {len(inactive_users)} inactive sessions")
            
            # 🔮 FUTURE: Add workspace archiving for completely inactive workspaces
            # 🔮 FUTURE: Add session recovery for temporary disconnects
            
        except Exception as e:
            logger.error(f"Session cleanup error: {e}")
