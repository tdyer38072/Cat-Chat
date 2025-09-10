# === campfire_routes.py ===
# 📁 Location: backend/server/
# 🔍 Purpose: API routes for CampfireBot community integration
# =====================================================

"""
CampfireBot API Routes
Handles HTTP endpoints for community integration:
- Thread scanning and discovery
- User feed personalization
- Community browsing
- Engagement scheduling
- Notifications management
"""

from flask import Blueprint, request, jsonify
import logging
import asyncio
from datetime import datetime
from typing import Dict, Any

# Import CampfireBot
try:
    from bots.campfire_bot import CampfireBot
except ImportError:
    from ..bots.campfire_bot import CampfireBot

logger = logging.getLogger(__name__)

# Create blueprint
campfire_bp = Blueprint('campfire', __name__, url_prefix='/api/campfire')

# Initialize CampfireBot instance
campfire_bot = CampfireBot()

# [CLAUDE ENHANCEMENT] - Helper decorator for async route handlers
def async_route(f):
    """Decorator to handle async functions in Flask routes"""
    def wrapper(*args, **kwargs):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(f(*args, **kwargs))
            loop.close()
            return result
        except Exception as e:
            logger.error(f"Async route error: {e}")
            return jsonify({"error": str(e), "bot": "CampfireBot"}), 500
    wrapper.__name__ = f.__name__
    return wrapper

@campfire_bp.route('/scan', methods=['POST'])
@async_route
async def scan_community():
    """Scan community for new threads and content"""
    try:
        data = request.get_json() or {}
        
        # Add request metadata
        data.update({
            'requested_by': request.remote_addr,
            'timestamp': datetime.now().isoformat()
        })
        
        result = await campfire_bot.process_command('scan_community', data)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Scan community error: {e}")
        return jsonify({"error": str(e), "bot": "CampfireBot"}), 500

@campfire_bp.route('/feed', methods=['POST'])
@async_route
async def get_user_feed():
    """Get personalized community feed for user"""
    try:
        data = request.get_json() or {}
        
        # Extract user identification
        user_id = data.get('user_id', request.remote_addr)
        data['user_id'] = user_id
        
        result = await campfire_bot.process_command('get_user_feed', data)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Get feed error: {e}")
        return jsonify({"error": str(e), "bot": "CampfireBot"}), 500

@campfire_bp.route('/trending', methods=['POST'])
@async_route
async def get_trending():
    """Get trending topics and discussions"""
    try:
        data = request.get_json() or {}
        
        result = await campfire_bot.process_command('get_trending', data)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Get trending error: {e}")
        return jsonify({"error": str(e), "bot": "CampfireBot"}), 500

@campfire_bp.route('/search', methods=['POST'])
@async_route
async def search_community():
    """Search community content"""
    try:
        data = request.get_json() or {}
        
        if not data.get('query'):
            return jsonify({"error": "Search query required", "bot": "CampfireBot"}), 400
        
        result = await campfire_bot.process_command('search_community', data)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Search error: {e}")
        return jsonify({"error": str(e), "bot": "CampfireBot"}), 500

@campfire_bp.route('/create', methods=['POST'])
@async_route
async def create_thread():
    """Create new community thread"""
    try:
        data = request.get_json() or {}
        
        # Validate required fields
        required_fields = ['title', 'content']
        missing_fields = [field for field in required_fields if not data.get(field)]
        
        if missing_fields:
            return jsonify({
                "error": f"Missing required fields: {', '.join(missing_fields)}",
                "bot": "CampfireBot"
            }), 400
        
        # Add user identification
        user_id = data.get('user_id', request.remote_addr)
        data['user_id'] = user_id
        
        result = await campfire_bot.process_command('create_thread', data)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Create thread error: {e}")
        return jsonify({"error": str(e), "bot": "CampfireBot"}), 500

@campfire_bp.route('/reply', methods=['POST'])
@async_route
async def reply_to_thread():
    """Reply to existing thread"""
    try:
        data = request.get_json() or {}
        
        # Validate required fields
        required_fields = ['thread_id', 'content']
        missing_fields = [field for field in required_fields if not data.get(field)]
        
        if missing_fields:
            return jsonify({
                "error": f"Missing required fields: {', '.join(missing_fields)}",
                "bot": "CampfireBot"
            }), 400
        
        # Add user identification
        user_id = data.get('user_id', request.remote_addr)
        data['user_id'] = user_id
        
        result = await campfire_bot.process_command('reply_to_thread', data)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Reply error: {e}")
        return jsonify({"error": str(e), "bot": "CampfireBot"}), 500

@campfire_bp.route('/embedded', methods=['POST'])
@async_route
async def get_embedded_data():
    """Get data for embedded community browser"""
    try:
        data = request.get_json() or {}
        
        # Add user identification
        user_id = data.get('user_id', request.remote_addr)
        data['user_id'] = user_id
        
        result = await campfire_bot.process_command('browse_embedded', data)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Embedded browser error: {e}")
        return jsonify({"error": str(e), "bot": "CampfireBot"}), 500

@campfire_bp.route('/notifications', methods=['POST'])
@async_route
async def get_notifications():
    """Get user notifications from community"""
    try:
        data = request.get_json() or {}
        
        # Add user identification
        user_id = data.get('user_id', request.remote_addr)
        data['user_id'] = user_id
        
        result = await campfire_bot.process_command('get_notifications', data)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Notifications error: {e}")
        return jsonify({"error": str(e), "bot": "CampfireBot"}), 500

@campfire_bp.route('/schedule', methods=['POST'])
@async_route
async def schedule_engagement():
    """Schedule engagement activities"""
    try:
        data = request.get_json() or {}
        
        # Add user identification
        user_id = data.get('user_id', request.remote_addr)
        data['user_id'] = user_id
        
        result = await campfire_bot.process_command('schedule_engagement', data)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Schedule engagement error: {e}")
        return jsonify({"error": str(e), "bot": "CampfireBot"}), 500

@campfire_bp.route('/threads', methods=['GET'])
@async_route
async def get_relevant_threads():
    """Get threads relevant to user interests"""
    try:
        # Get query parameters
        user_id = request.args.get('user_id', request.remote_addr)
        category = request.args.get('category')
        limit = int(request.args.get('limit', 10))
        interests = request.args.getlist('interests')
        
        data = {
            'user_id': user_id,
            'category': category,
            'limit': limit,
            'interests': interests
        }
        
        result = await campfire_bot.process_command('get_threads', data)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Get threads error: {e}")
        return jsonify({"error": str(e), "bot": "CampfireBot"}), 500

@campfire_bp.route('/status', methods=['GET'])
def get_status():
    """Get CampfireBot status"""
    try:
        return jsonify({
            "status": "active",
            "bot": "CampfireBot",
            "version": "1.0.0",
            "features": [
                "community_scanning",
                "thread_management", 
                "personalized_feeds",
                "embedded_browsing",
                "engagement_scheduling"
            ],
            "last_scan": getattr(campfire_bot, 'last_scan_time', None),
            "cached_threads": len(getattr(campfire_bot, 'threads_cache', {})),
            "active_users": len(getattr(campfire_bot, 'user_profiles', {}))
        })
        
    except Exception as e:
        logger.error(f"Status error: {e}")
        return jsonify({"error": str(e), "bot": "CampfireBot"}), 500

@campfire_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Basic health check
        health_status = {
            "status": "healthy",
            "bot": "CampfireBot",
            "timestamp": datetime.now().isoformat(),
            "components": {
                "api_connectivity": "unknown",
                "cache_status": "active",
                "background_tasks": "active"
            }
        }
        
        # Test API connectivity if possible
        if hasattr(campfire_bot, 'api_base') and campfire_bot.api_base:
            health_status["components"]["api_connectivity"] = "configured"
        
        return jsonify(health_status)
        
    except Exception as e:
        logger.error(f"Health check error: {e}")
        return jsonify({
            "status": "unhealthy",
            "bot": "CampfireBot", 
            "error": str(e)
        }), 500

# [CLAUDE ENHANCEMENT] - Error handlers for better debugging
@campfire_bp.errorhandler(400)
def bad_request(error):
    return jsonify({
        "error": "Bad request",
        "bot": "CampfireBot",
        "details": str(error)
    }), 400

@campfire_bp.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Endpoint not found",
        "bot": "CampfireBot",
        "available_endpoints": [
            "/scan", "/feed", "/trending", "/search", 
            "/create", "/reply", "/embedded", "/notifications",
            "/schedule", "/threads", "/status", "/health"
        ]
    }), 404

@campfire_bp.errorhandler(500)
def internal_error(error):
    return jsonify({
        "error": "Internal server error",
        "bot": "CampfireBot",
        "details": str(error)
    }), 500

# Export blueprint
def register_campfire_routes(app):
    """Register CampfireBot routes with Flask app"""
    app.register_blueprint(campfire_bp)
    logger.info("CampfireBot routes registered")

# Route metadata for documentation
ROUTE_METADATA = {
    "blueprint": "campfire",
    "prefix": "/api/campfire",
    "routes": [
        {"path": "/scan", "methods": ["POST"], "description": "Scan community for new content"},
        {"path": "/feed", "methods": ["POST"], "description": "Get personalized user feed"},
        {"path": "/trending", "methods": ["POST"], "description": "Get trending topics"},
        {"path": "/search", "methods": ["POST"], "description": "Search community content"},
        {"path": "/create", "methods": ["POST"], "description": "Create new thread"},
        {"path": "/reply", "methods": ["POST"], "description": "Reply to thread"},
        {"path": "/embedded", "methods": ["POST"], "description": "Get embedded browser data"},
        {"path": "/notifications", "methods": ["POST"], "description": "Get user notifications"},
        {"path": "/schedule", "methods": ["POST"], "description": "Schedule engagement"},
        {"path": "/threads", "methods": ["GET"], "description": "Get relevant threads"},
        {"path": "/status", "methods": ["GET"], "description": "Get bot status"},
        {"path": "/health", "methods": ["GET"], "description": "Health check"}
    ]
}
