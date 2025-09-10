#!/usr/bin/env python3
"""
CAT CHAT Collaboration API Routes
Purpose: RESTful API endpoints for real-time collaboration features
Integration: Works with WebSocket events from collaboration_engine.py
"""

from flask import Blueprint, request, jsonify, current_app
import logging
import time
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)

# Create collaboration blueprint
collaboration_bp = Blueprint('collaboration', __name__)

def get_collaboration_engine():
    """Get collaboration engine from app config"""
    return current_app.config.get('COLLABORATION_ENGINE')

def get_hierarchical_brain():
    """Get hierarchical brain from app config"""
    return current_app.config.get('HIERARCHICAL_BRAIN')

# === WORKSPACE MANAGEMENT ===

@collaboration_bp.route('/workspaces', methods=['GET'])
def get_user_workspaces():
    """
    Get workspaces accessible to the current user
    
    🔮 FUTURE ENHANCEMENT: Add workspace search and filtering
    🔮 FUTURE ENHANCEMENT: Add pagination for large workspace lists
    🔮 FUTURE ENHANCEMENT: Add workspace templates and categories
    """
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({'error': 'user_id required'}), 400
        
        collaboration_engine = get_collaboration_engine()
        if not collaboration_engine:
            return jsonify({'error': 'Collaboration features not available'}), 503
        
        workspaces = collaboration_engine.get_user_workspaces(user_id)
        
        return jsonify({
            'success': True,
            'workspaces': workspaces,
            'count': len(workspaces),
            'timestamp': time.time()
        })
        
    except Exception as e:
        logger.error(f"Get workspaces error: {e}")
        return jsonify({'error': 'Failed to get workspaces'}), 500

@collaboration_bp.route('/workspaces', methods=['POST'])
def create_workspace():
    """
    Create a new collaborative workspace
    
    🔮 FUTURE ENHANCEMENT: Add workspace permission templates
    🔮 FUTURE ENHANCEMENT: Add automatic member invitation
    🔮 FUTURE ENHANCEMENT: Add workspace governance policies
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Request body required'}), 400
        
        # Validate required fields
        creator_id = data.get('creator_id')
        workspace_name = data.get('workspace_name')
        
        if not creator_id or not workspace_name:
            return jsonify({'error': 'creator_id and workspace_name required'}), 400
        
        collaboration_engine = get_collaboration_engine()
        if not collaboration_engine:
            return jsonify({'error': 'Collaboration features not available'}), 503
        
        # Create workspace
        workspace_id = collaboration_engine.create_workspace(
            creator_id=creator_id,
            workspace_name=workspace_name,
            department=data.get('department'),
            members=data.get('members', [creator_id])
        )
        
        if workspace_id:
            return jsonify({
                'success': True,
                'workspace_id': workspace_id,
                'workspace_name': workspace_name,
                'created_at': time.time(),
                'message': 'Workspace created successfully'
            })
        else:
            return jsonify({'error': 'Failed to create workspace'}), 500
            
    except Exception as e:
        logger.error(f"Create workspace error: {e}")
        return jsonify({'error': 'Failed to create workspace'}), 500

@collaboration_bp.route('/workspaces/<workspace_id>', methods=['GET'])
def get_workspace_details():
    """
    Get detailed information about a specific workspace
    
    🔮 FUTURE ENHANCEMENT: Add workspace activity timeline
    🔮 FUTURE ENHANCEMENT: Add member role information
    🔮 FUTURE ENHANCEMENT: Add workspace analytics summary
    """
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({'error': 'user_id required'}), 400
        
        collaboration_engine = get_collaboration_engine()
        if not collaboration_engine:
            return jsonify({'error': 'Collaboration features not available'}), 503
        
        # Check if user has access to this workspace
        user_workspaces = collaboration_engine.get_user_workspaces(user_id)
        workspace_ids = [ws['id'] for ws in user_workspaces]
        
        if workspace_id not in workspace_ids:
            return jsonify({'error': 'Access denied to workspace'}), 403
        
        # Get workspace state
        workspace_state = collaboration_engine._get_workspace_state(workspace_id)
        
        return jsonify({
            'success': True,
            'workspace': workspace_state,
            'timestamp': time.time()
        })
        
    except Exception as e:
        logger.error(f"Get workspace details error: {e}")
        return jsonify({'error': 'Failed to get workspace details'}), 500

# === KNOWLEDGE SHARING ===

@collaboration_bp.route('/workspaces/<workspace_id>/conversations', methods=['GET'])
def get_workspace_conversations():
    """
    Get conversation history for a workspace
    
    🔮 FUTURE ENHANCEMENT: Add conversation search and filtering
    🔮 FUTURE ENHANCEMENT: Add conversation threading
    🔮 FUTURE ENHANCEMENT: Add conversation export functionality
    """
    try:
        user_id = request.args.get('user_id')
        limit = int(request.args.get('limit', 50))
        
        if not user_id:
            return jsonify({'error': 'user_id required'}), 400
        
        collaboration_engine = get_collaboration_engine()
        if not collaboration_engine:
            return jsonify({'error': 'Collaboration features not available'}), 503
        
        # Verify access
        if not collaboration_engine._is_user_in_workspace(user_id, workspace_id):
            # Check if user has workspace access even if not currently joined
            user_workspaces = collaboration_engine.get_user_workspaces(user_id)
            workspace_ids = [ws['id'] for ws in user_workspaces]
            
            if workspace_id not in workspace_ids:
                return jsonify({'error': 'Access denied to workspace'}), 403
        
        # Get shared conversations
        shared_conversations = collaboration_engine.shared_memories.get(workspace_id, [])
        
        # Apply limit
        conversations = shared_conversations[-limit:] if limit > 0 else shared_conversations
        
        return jsonify({
            'success': True,
            'conversations': conversations,
            'count': len(conversations),
            'total_conversations': len(shared_conversations),
            'workspace_id': workspace_id,
            'timestamp': time.time()
        })
        
    except Exception as e:
        logger.error(f"Get workspace conversations error: {e}")
        return jsonify({'error': 'Failed to get conversations'}), 500

@collaboration_bp.route('/workspaces/<workspace_id>/conversations', methods=['POST'])
def share_conversation():
    """
    Share a conversation in a workspace (non-WebSocket endpoint)
    
    🔮 FUTURE ENHANCEMENT: Add conversation approval workflow
    🔮 FUTURE ENHANCEMENT: Add conversation tagging and categorization
    🔮 FUTURE ENHANCEMENT: Add conversation summarization
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Request body required'}), 400
        
        user_id = data.get('user_id')
        conversation = data.get('conversation', {})
        
        if not user_id:
            return jsonify({'error': 'user_id required'}), 400
        
        collaboration_engine = get_collaboration_engine()
        if not collaboration_engine:
            return jsonify({'error': 'Collaboration features not available'}), 503
        
        # Verify workspace access
        user_workspaces = collaboration_engine.get_user_workspaces(user_id)
        workspace_ids = [ws['id'] for ws in user_workspaces]
        
        if workspace_id not in workspace_ids:
            return jsonify({'error': 'Access denied to workspace'}), 403
        
        # Create conversation entry
        conversation_entry = {
            'id': f"conv_{int(time.time())}_{user_id}",
            'user_id': user_id,
            'user_message': conversation.get('user_message', ''),
            'ai_response': conversation.get('ai_response', ''),
            'persona_id': conversation.get('persona_id', 'default'),
            'timestamp': time.time(),
            'workspace_id': workspace_id,
            'shared_via': 'api'  # Distinguish from WebSocket shares
        }
        
        # Add to shared memory
        with collaboration_engine.lock:
            collaboration_engine.shared_memories[workspace_id].append(conversation_entry)
            # Keep only last 100 conversations per workspace
            collaboration_engine.shared_memories[workspace_id] = \
                collaboration_engine.shared_memories[workspace_id][-100:]
        
        # Add to hierarchical brain if available
        hierarchical_brain = get_hierarchical_brain()
        if hierarchical_brain:
            hierarchical_brain.add_knowledge(
                content=f"Q: {conversation.get('user_message', '')}\\nA: {conversation.get('ai_response', '')}",
                author_id=user_id,
                department=workspace_id,  # Use workspace as department for now
                tags=['shared_conversation', 'collaborative', 'api_shared']
            )
        
        # Emit WebSocket event if socket exists
        if hasattr(collaboration_engine, 'socketio'):
            collaboration_engine.socketio.emit('conversation_shared', 
                                             conversation_entry, 
                                             room=workspace_id)
        
        return jsonify({
            'success': True,
            'conversation_id': conversation_entry['id'],
            'workspace_id': workspace_id,
            'shared_at': conversation_entry['timestamp'],
            'message': 'Conversation shared successfully'
        })
        
    except Exception as e:
        logger.error(f"Share conversation error: {e}")
        return jsonify({'error': 'Failed to share conversation'}), 500

# === ENTERPRISE KNOWLEDGE MANAGEMENT ===

@collaboration_bp.route('/knowledge/search', methods=['GET'])
def search_enterprise_knowledge():
    """
    Search enterprise knowledge with role-based access
    
    🔮 FUTURE ENHANCEMENT: Add semantic search with vector embeddings
    🔮 FUTURE ENHANCEMENT: Add personalized ranking based on user behavior
    🔮 FUTURE ENHANCEMENT: Add knowledge recommendation engine
    """
    try:
        user_id = request.args.get('user_id')
        query = request.args.get('query', '')
        department = request.args.get('department')
        limit = int(request.args.get('limit', 20))
        
        if not user_id or not query:
            return jsonify({'error': 'user_id and query required'}), 400
        
        hierarchical_brain = get_hierarchical_brain()
        if not hierarchical_brain:
            return jsonify({'error': 'Enterprise knowledge features not available'}), 503
        
        # Search knowledge
        knowledge_results = hierarchical_brain.search_knowledge(
            query=query,
            requesting_user_id=user_id,
            limit=limit,
            department=department
        )
        
        return jsonify({
            'success': True,
            'query': query,
            'results': knowledge_results,
            'count': len(knowledge_results),
            'department_filter': department,
            'timestamp': time.time()
        })
        
    except Exception as e:
        logger.error(f"Knowledge search error: {e}")
        return jsonify({'error': 'Failed to search knowledge'}), 500

@collaboration_bp.route('/knowledge', methods=['POST'])
def add_enterprise_knowledge():
    """
    Add knowledge to enterprise brain system
    
    🔮 FUTURE ENHANCEMENT: Add bulk knowledge import
    🔮 FUTURE ENHANCEMENT: Add knowledge approval workflow
    🔮 FUTURE ENHANCEMENT: Add automatic knowledge classification
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Request body required'}), 400
        
        user_id = data.get('user_id')
        content = data.get('content')
        department = data.get('department', 'general')
        tags = data.get('tags', [])
        
        if not user_id or not content:
            return jsonify({'error': 'user_id and content required'}), 400
        
        hierarchical_brain = get_hierarchical_brain()
        if not hierarchical_brain:
            return jsonify({'error': 'Enterprise knowledge features not available'}), 503
        
        # Add knowledge
        knowledge_id = hierarchical_brain.add_knowledge(
            content=content,
            author_id=user_id,
            department=department,
            tags=tags,
            auto_classify=data.get('auto_classify', True)
        )
        
        if knowledge_id:
            return jsonify({
                'success': True,
                'knowledge_id': knowledge_id,
                'department': department,
                'tags': tags,
                'created_at': time.time(),
                'message': 'Knowledge added successfully'
            })
        else:
            return jsonify({'error': 'Failed to add knowledge'}), 500
            
    except Exception as e:
        logger.error(f"Add knowledge error: {e}")
        return jsonify({'error': 'Failed to add knowledge'}), 500

# === ANALYTICS AND REPORTING ===

@collaboration_bp.route('/analytics/collaboration', methods=['GET'])
def get_collaboration_analytics():
    """
    Get collaboration analytics for authorized users
    
    🔮 FUTURE ENHANCEMENT: Add real-time analytics dashboard
    🔮 FUTURE ENHANCEMENT: Add predictive collaboration insights
    🔮 FUTURE ENHANCEMENT: Add team effectiveness metrics
    """
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({'error': 'user_id required'}), 400
        
        collaboration_engine = get_collaboration_engine()
        if not collaboration_engine:
            return jsonify({'error': 'Collaboration features not available'}), 503
        
        # Get analytics
        analytics = collaboration_engine.get_collaboration_analytics(user_id)
        
        return jsonify({
            'success': True,
            'analytics': analytics,
            'generated_for': user_id,
            'timestamp': time.time()
        })
        
    except Exception as e:
        logger.error(f"Collaboration analytics error: {e}")
        return jsonify({'error': 'Failed to get analytics'}), 500

@collaboration_bp.route('/analytics/knowledge', methods=['GET'])
def get_knowledge_analytics():
    """
    Get enterprise knowledge analytics
    
    🔮 FUTURE ENHANCEMENT: Add knowledge ROI calculations
    🔮 FUTURE ENHANCEMENT: Add knowledge gap analysis
    🔮 FUTURE ENHANCEMENT: Add predictive knowledge needs
    """
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({'error': 'user_id required'}), 400
        
        hierarchical_brain = get_hierarchical_brain()
        if not hierarchical_brain:
            return jsonify({'error': 'Enterprise knowledge features not available'}), 503
        
        # Get analytics
        analytics = hierarchical_brain.get_knowledge_analytics(user_id)
        
        return jsonify({
            'success': True,
            'analytics': analytics,
            'generated_for': user_id,
            'timestamp': time.time()
        })
        
    except Exception as e:
        logger.error(f"Knowledge analytics error: {e}")
        return jsonify({'error': 'Failed to get analytics'}), 500

# === USER MANAGEMENT ===

@collaboration_bp.route('/users/<user_id>/role', methods=['GET'])
def get_user_role():
    """
    Get user role information
    
    🔮 FUTURE ENHANCEMENT: Add role history tracking
    🔮 FUTURE ENHANCEMENT: Add role permission details
    🔮 FUTURE ENHANCEMENT: Add automatic role suggestions
    """
    try:
        requesting_user = request.args.get('requesting_user')
        if not requesting_user:
            return jsonify({'error': 'requesting_user required'}), 400
        
        hierarchical_brain = get_hierarchical_brain()
        if not hierarchical_brain:
            return jsonify({'error': 'Enterprise features not available'}), 503
        
        # Check authorization (users can view their own role, managers can view subordinates)
        requesting_role = hierarchical_brain.get_user_role(requesting_user)
        target_role = hierarchical_brain.get_user_role(user_id)
        
        if not requesting_role:
            return jsonify({'error': 'Requesting user not authorized'}), 403
        
        # Authorization logic
        can_view = False
        if requesting_user == user_id:  # Self
            can_view = True
        elif requesting_role.tier.value >= 3:  # Management+
            can_view = True
        elif target_role and requesting_role.department == target_role.department:  # Same department
            can_view = True
        
        if not can_view:
            return jsonify({'error': 'Access denied'}), 403
        
        if target_role:
            role_info = {
                'user_id': target_role.user_id,
                'email': target_role.email,
                'tier': target_role.tier.name,
                'tier_value': target_role.tier.value,
                'department': target_role.department,
                'title': target_role.title,
                'access_groups': target_role.access_groups
            }
            
            # Add management info for authorized users
            if requesting_role.tier.value >= 3:
                role_info.update({
                    'reports_to': target_role.reports_to,
                    'direct_reports': target_role.direct_reports
                })
            
            return jsonify({
                'success': True,
                'role': role_info,
                'timestamp': time.time()
            })
        else:
            return jsonify({'error': 'User role not found'}), 404
            
    except Exception as e:
        logger.error(f"Get user role error: {e}")
        return jsonify({'error': 'Failed to get user role'}), 500

@collaboration_bp.route('/users/<user_id>/role', methods=['POST'])
def set_user_role():
    """
    Set or update user role (management only)
    
    🔮 FUTURE ENHANCEMENT: Add role change approval workflow
    🔮 FUTURE ENHANCEMENT: Add automatic role sync with HR systems
    🔮 FUTURE ENHANCEMENT: Add role change impact analysis
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Request body required'}), 400
        
        requesting_user = data.get('requesting_user')
        if not requesting_user:
            return jsonify({'error': 'requesting_user required'}), 400
        
        hierarchical_brain = get_hierarchical_brain()
        if not hierarchical_brain:
            return jsonify({'error': 'Enterprise features not available'}), 503
        
        # Check authorization (management+ only)
        requesting_role = hierarchical_brain.get_user_role(requesting_user)
        if not requesting_role or requesting_role.tier.value < 3:
            return jsonify({'error': 'Management authorization required'}), 403
        
        # Import UserRole and KnowledgeTier
        from enterprise_brain.hierarchical_brain_manager import UserRole, KnowledgeTier
        
        # Create user role
        try:
            tier = KnowledgeTier[data.get('tier', 'EMPLOYEE').upper()]
        except KeyError:
            return jsonify({'error': 'Invalid tier value'}), 400
        
        user_role = UserRole(
            user_id=user_id,
            email=data.get('email', ''),
            tier=tier,
            department=data.get('department', 'general'),
            title=data.get('title', ''),
            reports_to=data.get('reports_to'),
            direct_reports=data.get('direct_reports', []),
            access_groups=data.get('access_groups', [])
        )
        
        # Add role
        success = hierarchical_brain.add_user_role(user_role)
        
        if success:
            return jsonify({
                'success': True,
                'user_id': user_id,
                'role_updated': True,
                'tier': tier.name,
                'department': user_role.department,
                'updated_by': requesting_user,
                'timestamp': time.time(),
                'message': 'User role updated successfully'
            })
        else:
            return jsonify({'error': 'Failed to update user role'}), 500
            
    except Exception as e:
        logger.error(f"Set user role error: {e}")
        return jsonify({'error': 'Failed to set user role'}), 500

# === SYSTEM MAINTENANCE ===

@collaboration_bp.route('/system/cleanup', methods=['POST'])
def cleanup_collaboration_system():
    """
    Cleanup inactive sessions and optimize storage
    
    🔮 FUTURE ENHANCEMENT: Add scheduled cleanup automation
    🔮 FUTURE ENHANCEMENT: Add cleanup impact reporting
    🔮 FUTURE ENHANCEMENT: Add selective cleanup options
    """
    try:
        data = request.get_json() or {}
        requesting_user = data.get('requesting_user')
        timeout_minutes = data.get('timeout_minutes', 30)
        
        if not requesting_user:
            return jsonify({'error': 'requesting_user required'}), 400
        
        hierarchical_brain = get_hierarchical_brain()
        collaboration_engine = get_collaboration_engine()
        
        # Check authorization (management+ only)
        if hierarchical_brain:
            requesting_role = hierarchical_brain.get_user_role(requesting_user)
            if not requesting_role or requesting_role.tier.value < 3:
                return jsonify({'error': 'Management authorization required'}), 403
        
        cleanup_results = {}
        
        # Cleanup collaboration sessions
        if collaboration_engine:
            collaboration_engine.cleanup_inactive_sessions(timeout_minutes)
            cleanup_results['sessions_cleaned'] = True
        
        # Optimize knowledge storage
        if hierarchical_brain:
            optimization_stats = hierarchical_brain.optimize_knowledge_storage()
            cleanup_results['knowledge_optimization'] = optimization_stats
        
        return jsonify({
            'success': True,
            'cleanup_results': cleanup_results,
            'performed_by': requesting_user,
            'timestamp': time.time(),
            'message': 'System cleanup completed successfully'
        })
        
    except Exception as e:
        logger.error(f"System cleanup error: {e}")
        return jsonify({'error': 'Failed to cleanup system'}), 500

# === HEALTH CHECK ===

@collaboration_bp.route('/health', methods=['GET'])
def collaboration_health():
    """
    Health check for collaboration services
    
    🔮 FUTURE ENHANCEMENT: Add detailed service health metrics
    🔮 FUTURE ENHANCEMENT: Add performance benchmarking
    🔮 FUTURE ENHANCEMENT: Add capacity planning insights
    """
    try:
        collaboration_engine = get_collaboration_engine()
        hierarchical_brain = get_hierarchical_brain()
        
        health_status = {
            'collaboration_engine': bool(collaboration_engine),
            'hierarchical_brain': bool(hierarchical_brain),
            'websocket_support': hasattr(collaboration_engine, 'socketio') if collaboration_engine else False,
            'active_workspaces': len(collaboration_engine.active_workspaces) if collaboration_engine else 0,
            'active_sessions': len(collaboration_engine.user_sessions) if collaboration_engine else 0,
            'knowledge_entries': len(hierarchical_brain.knowledge_entries) if hierarchical_brain else 0,
            'user_roles': len(hierarchical_brain.user_roles) if hierarchical_brain else 0,
            'timestamp': time.time()
        }
        
        # Determine overall health
        all_healthy = (
            health_status['collaboration_engine'] and 
            health_status['hierarchical_brain']
        )
        
        return jsonify({
            'status': 'healthy' if all_healthy else 'degraded',
            'collaboration_features_available': all_healthy,
            'services': health_status,
            'message': 'All collaboration services operational' if all_healthy else 'Some services unavailable'
        }), 200 if all_healthy else 503
        
    except Exception as e:
        logger.error(f"Collaboration health check error: {e}")
        return jsonify({
            'status': 'unhealthy',
            'error': 'Health check failed',
            'timestamp': time.time()
        }), 500

# === SECURITY & AUDIT ENDPOINTS ===

@collaboration_bp.route('/security/audit-log', methods=['GET'])
def get_security_audit_log():
    """
    Get security audit log for memory access attempts (Management+ only)
    
    🔒 SECURITY FEATURE: Track all memory access for compliance
    """
    try:
        requesting_user = request.args.get('requesting_user')
        limit = int(request.args.get('limit', 100))
        
        if not requesting_user:
            return jsonify({'error': 'requesting_user required'}), 400
        
        hierarchical_brain = get_hierarchical_brain()
        if not hierarchical_brain:
            return jsonify({'error': 'Enterprise security features not available'}), 503
        
        # Get audit log
        audit_entries = hierarchical_brain.get_access_audit_log(requesting_user, limit)
        
        return jsonify({
            'success': True,
            'audit_entries': audit_entries,
            'count': len(audit_entries),
            'requested_by': requesting_user,
            'timestamp': time.time(),
            'security_note': 'Audit log contains all memory access attempts for compliance tracking'
        })
        
    except Exception as e:
        logger.error(f"Security audit log error: {e}")
        return jsonify({'error': 'Failed to get security audit log'}), 500

@collaboration_bp.route('/security/user-access-summary', methods=['GET'])
def get_user_access_summary():
    """
    Get user's access summary - what they can and cannot access
    
    🔒 SECURITY FEATURE: Transparency about access boundaries
    """
    try:
        user_id = request.args.get('user_id')
        
        if not user_id:
            return jsonify({'error': 'user_id required'}), 400
        
        hierarchical_brain = get_hierarchical_brain()
        if not hierarchical_brain:
            return jsonify({'error': 'Enterprise security features not available'}), 503
        
        # Get access summary
        access_summary = hierarchical_brain.get_user_access_summary(user_id)
        
        if 'error' in access_summary:
            return jsonify(access_summary), 404
        
        return jsonify({
            'success': True,
            'access_summary': access_summary,
            'timestamp': time.time(),
            'security_policy': 'strict_tier_isolation',
            'message': 'This summary shows your current access permissions based on your role and tier'
        })
        
    except Exception as e:
        logger.error(f"User access summary error: {e}")
        return jsonify({'error': 'Failed to get user access summary'}), 500

@collaboration_bp.route('/security/validate-isolation', methods=['POST'])
def validate_memory_isolation():
    """
    Validate memory isolation system integrity (Management+ only)
    
    🔒 SECURITY FEATURE: System security validation
    """
    try:
        data = request.get_json() or {}
        requesting_user = data.get('requesting_user')
        
        if not requesting_user:
            return jsonify({'error': 'requesting_user required'}), 400
        
        hierarchical_brain = get_hierarchical_brain()
        if not hierarchical_brain:
            return jsonify({'error': 'Enterprise security features not available'}), 503
        
        # Check authorization (management+ only)
        requesting_role = hierarchical_brain.get_user_role(requesting_user)
        if not requesting_role or requesting_role.tier.value < 3:
            return jsonify({'error': 'Management authorization required for security validation'}), 403
        
        # Run validation
        validation_results = hierarchical_brain.validate_memory_isolation()
        
        # Determine response status
        status_code = 200 if validation_results.get('overall_valid', False) else 500
        
        return jsonify({
            'success': validation_results.get('overall_valid', False),
            'validation_results': validation_results,
            'validated_by': requesting_user,
            'timestamp': time.time(),
            'security_status': 'SECURE' if validation_results.get('overall_valid', False) else 'SECURITY_ISSUES_DETECTED'
        }), status_code
        
    except Exception as e:
        logger.error(f"Memory isolation validation error: {e}")
        return jsonify({'error': 'Failed to validate memory isolation'}), 500

@collaboration_bp.route('/security/tier-matrix', methods=['GET'])
def get_tier_access_matrix():
    """
    Get the tier access matrix for transparency
    
    🔒 SECURITY FEATURE: Show access control rules
    """
    try:
        hierarchical_brain = get_hierarchical_brain()
        if not hierarchical_brain:
            return jsonify({'error': 'Enterprise security features not available'}), 503
        
        # Get access matrix from isolation enforcer
        isolation_enforcer = hierarchical_brain._isolation_enforcer
        access_matrix = isolation_enforcer.access_matrix
        
        # Create human-readable version
        tier_names = {
            1: "Employee",
            2: "Team Lead", 
            3: "Management",
            4: "Senior Management",
            5: "Executive"
        }
        
        readable_matrix = {}
        for tier, accessible_tiers in access_matrix.items():
            readable_matrix[tier_names[tier]] = {
                'tier_number': tier,
                'can_access_tiers': accessible_tiers,
                'can_access_names': [tier_names[t] for t in accessible_tiers],
                'access_count': len(accessible_tiers)
            }
        
        return jsonify({
            'success': True,
            'tier_access_matrix': readable_matrix,
            'security_policy': 'strict_tier_isolation',
            'principle': 'Users can only access memories at their tier level or below - NO upward access',
            'timestamp': time.time(),
            'examples': {
                'employee_access': 'Employee (1) can ONLY see Employee (1) memories',
                'management_access': 'Management (3) can see Management (3), Team Lead (2), Employee (1) memories',
                'executive_access': 'Executive (5) can see ALL tier memories (5, 4, 3, 2, 1)'
            }
        })
        
    except Exception as e:
        logger.error(f"Tier matrix error: {e}")
        return jsonify({'error': 'Failed to get tier access matrix'}), 500
@collaboration_bp.errorhandler(400)
def bad_request(error):
    return jsonify({
        'error': 'Bad Request',
        'message': 'Invalid request parameters',
        'timestamp': time.time()
    }), 400

@collaboration_bp.errorhandler(403)
def forbidden(error):
    return jsonify({
        'error': 'Forbidden',
        'message': 'Insufficient permissions for this operation',
        'timestamp': time.time()
    }), 403

@collaboration_bp.errorhandler(404)
def not_found(error):
    return jsonify({
        'error': 'Not Found',
        'message': 'Requested resource not found',
        'timestamp': time.time()
    }), 404

@collaboration_bp.errorhandler(500)
def internal_error(error):
    logger.error(f"Collaboration API internal error: {error}")
    return jsonify({
        'error': 'Internal Server Error',
        'message': 'An error occurred processing your request',
        'timestamp': time.time()
    }), 500

# 🔮 FUTURE ENHANCEMENT: Add rate limiting for collaboration endpoints
# 🔮 FUTURE ENHANCEMENT: Add API versioning support
# 🔮 FUTURE ENHANCEMENT: Add comprehensive API documentation with OpenAPI/Swagger
