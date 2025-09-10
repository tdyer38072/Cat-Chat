#!/usr/bin/env python3
"""
Enhanced API Routes for CAT CHAT
Provides endpoints for themes, personas, enhanced memory, and settings
"""

from flask import Blueprint, request, jsonify
import logging
from datetime import datetime
from typing import Dict, Any

# Create blueprints
enhanced_bp = Blueprint('enhanced', __name__, url_prefix='/api')
logger = logging.getLogger(__name__)

# Import services (will be available after enhanced_memory_service.py is in place)
def get_enhanced_memory_service():
    """Get enhanced memory service instance"""
    try:
        from services.memory_service import get_memory_service
        return get_memory_service()
    except ImportError:
        logger.error("Enhanced memory service not available")
        return None

@enhanced_bp.route('/themes', methods=['GET'])
def get_themes():
    """Get available themes"""
    try:
        memory_service = get_enhanced_memory_service()
        if memory_service:
            themes = memory_service.get_themes()
            return jsonify(themes)
        else:
            # Fallback to direct file access
            from pathlib import Path
            import json
            
            theme_file = Path("cat_chat_themes.json")
            if theme_file.exists():
                with open(theme_file, 'r') as f:
                    return jsonify(json.load(f))
            
            return jsonify({"themes": []})
            
    except Exception as e:
        logger.error(f"Failed to get themes: {e}")
        return jsonify({"error": str(e)}), 500

@enhanced_bp.route('/themes/apply', methods=['POST'])
def apply_theme():
    """Apply a theme for the user"""
    try:
        data = request.get_json() or {}
        theme_id = data.get('theme_id')
        user_id = data.get('user_id', 'default')
        
        if not theme_id:
            return jsonify({"error": "theme_id is required"}), 400
        
        # Store theme preference
        from pathlib import Path
        import json
        
        settings_file = Path("cat_chat_settings.json")
        settings = {}
        
        if settings_file.exists():
            with open(settings_file, 'r') as f:
                settings = json.load(f)
        
        # Update theme setting
        if 'user_preferences' not in settings:
            settings['user_preferences'] = {}
        
        settings['user_preferences']['active_theme'] = theme_id
        settings['user_preferences']['theme_applied_at'] = datetime.now().isoformat()
        
        # Save settings
        with open(settings_file, 'w') as f:
            json.dump(settings, f, indent=2)
        
        return jsonify({
            "status": "success",
            "theme_id": theme_id,
            "message": f"Theme '{theme_id}' applied successfully"
        })
        
    except Exception as e:
        logger.error(f"Failed to apply theme: {e}")
        return jsonify({"error": str(e)}), 500

@enhanced_bp.route('/personas', methods=['GET'])
def get_personas():
    """Get available personas"""
    try:
        memory_service = get_enhanced_memory_service()
        if memory_service:
            personas = memory_service.get_personas()
            return jsonify({"personas": personas})
        else:
            # Fallback to direct file access
            from pathlib import Path
            import json
            
            persona_file = Path("../frontend/persona_pack.json")
            if persona_file.exists():
                with open(persona_file, 'r') as f:
                    data = json.load(f)
                    # Handle different persona file formats
                    if isinstance(data, list) and data:
                        if 'personas' in data[0]:
                            return jsonify({"personas": data[0]['personas']})
                        else:
                            return jsonify({"personas": data})
                    elif isinstance(data, dict):
                        return jsonify({"personas": data.get('personas', data)})
            
            return jsonify({"personas": []})
            
    except Exception as e:
        logger.error(f"Failed to get personas: {e}")
        return jsonify({"error": str(e)}), 500

@enhanced_bp.route('/personas/apply', methods=['POST'])
def apply_persona():
    """Apply a persona for the user"""
    try:
        data = request.get_json() or {}
        persona_id = data.get('persona_id')
        user_id = data.get('user_id', 'default')
        
        if not persona_id:
            return jsonify({"error": "persona_id is required"}), 400
        
        # Store persona preference
        from pathlib import Path
        import json
        
        settings_file = Path("cat_chat_settings.json")
        settings = {}
        
        if settings_file.exists():
            with open(settings_file, 'r') as f:
                settings = json.load(f)
        
        # Update persona setting
        if 'user_preferences' not in settings:
            settings['user_preferences'] = {}
        
        settings['user_preferences']['active_persona'] = persona_id
        settings['user_preferences']['persona_applied_at'] = datetime.now().isoformat()
        
        # Save settings
        with open(settings_file, 'w') as f:
            json.dump(settings, f, indent=2)
        
        return jsonify({
            "status": "success",
            "persona_id": persona_id,
            "message": f"Persona '{persona_id}' applied successfully"
        })
        
    except Exception as e:
        logger.error(f"Failed to apply persona: {e}")
        return jsonify({"error": str(e)}), 500

@enhanced_bp.route('/settings', methods=['GET'])
def get_settings():
    """Get user settings"""
    try:
        from pathlib import Path
        import json
        
        settings_file = Path("cat_chat_settings.json")
        if settings_file.exists():
            with open(settings_file, 'r') as f:
                settings = json.load(f)
        else:
            settings = {
                "tone": 5,
                "fluff_level": 3,
                "filter_level": 2,
                "use_memory": True,
                "enable_prediction": True,
                "enable_consolidation": True,
                "user_preferences": {}
            }
        
        return jsonify(settings)
        
    except Exception as e:
        logger.error(f"Failed to get settings: {e}")
        return jsonify({"error": str(e)}), 500

@enhanced_bp.route('/settings', methods=['POST'])
def update_settings():
    """Update user settings"""
    try:
        data = request.get_json() or {}
        
        from pathlib import Path
        import json
        
        settings_file = Path("cat_chat_settings.json")
        settings = {}
        
        if settings_file.exists():
            with open(settings_file, 'r') as f:
                settings = json.load(f)
        
        # Update settings
        settings.update(data)
        settings['last_updated'] = datetime.now().isoformat()
        
        # Save settings
        with open(settings_file, 'w') as f:
            json.dump(settings, f, indent=2)
        
        return jsonify({
            "status": "success",
            "message": "Settings updated successfully",
            "settings": settings
        })
        
    except Exception as e:
        logger.error(f"Failed to update settings: {e}")
        return jsonify({"error": str(e)}), 500

@enhanced_bp.route('/memory/search', methods=['POST'])
def search_memory():
    """Search memory using enhanced semantic search"""
    try:
        data = request.get_json() or {}
        query = data.get('query', '')
        limit = data.get('limit', 10)
        
        if not query:
            return jsonify({"error": "query is required"}), 400
        
        memory_service = get_enhanced_memory_service()
        if memory_service:
            results = memory_service.search_memories(query, limit=limit)
            return jsonify({
                "status": "success",
                "query": query,
                "results": results,
                "count": len(results)
            })
        else:
            return jsonify({"error": "Enhanced memory service not available"}), 503
        
    except Exception as e:
        logger.error(f"Memory search failed: {e}")
        return jsonify({"error": str(e)}), 500

@enhanced_bp.route('/memory/consolidate', methods=['POST'])
def consolidate_memory():
    """Trigger memory consolidation"""
    try:
        memory_service = get_enhanced_memory_service()
        if memory_service:
            result = memory_service.perform_memory_consolidation()
            return jsonify(result)
        else:
            return jsonify({"error": "Enhanced memory service not available"}), 503
        
    except Exception as e:
        logger.error(f"Memory consolidation failed: {e}")
        return jsonify({"error": str(e)}), 500

@enhanced_bp.route('/memory/cleanup', methods=['POST'])
def cleanup_memory():
    """Trigger memory cleanup and optimization"""
    try:
        data = request.get_json() or {}
        days = data.get('days', 30)
        
        memory_service = get_enhanced_memory_service()
        if memory_service:
            result = memory_service.perform_memory_cleanup(days=days)
            return jsonify(result)
        else:
            return jsonify({"error": "Enhanced memory service not available"}), 503
        
    except Exception as e:
        logger.error(f"Memory cleanup failed: {e}")
        return jsonify({"error": str(e)}), 500

@enhanced_bp.route('/memory/backup', methods=['POST'])
def backup_memory():
    """Create emergency memory backup"""
    try:
        memory_service = get_enhanced_memory_service()
        if memory_service:
            result = memory_service.create_emergency_backup()
            return jsonify(result)
        else:
            return jsonify({"error": "Enhanced memory service not available"}), 503
        
    except Exception as e:
        logger.error(f"Memory backup failed: {e}")
        return jsonify({"error": str(e)}), 500

@enhanced_bp.route('/memory/analytics', methods=['GET'])
def memory_analytics():
    """Get comprehensive memory analytics"""
    try:
        memory_service = get_enhanced_memory_service()
        if memory_service:
            stats = memory_service.get_comprehensive_stats()
            return jsonify({
                "status": "success",
                "analytics": stats,
                "timestamp": datetime.now().isoformat()
            })
        else:
            return jsonify({"error": "Enhanced memory service not available"}), 503
        
    except Exception as e:
        logger.error(f"Memory analytics failed: {e}")
        return jsonify({"error": str(e)}), 500

@enhanced_bp.route('/chat/enhanced', methods=['POST'])
def enhanced_chat():
    """Enhanced chat endpoint with persona and memory integration"""
    try:
        data = request.get_json() or {}
        message = data.get('message', '')
        persona_id = data.get('persona_id', 'default')
        user_id = data.get('user_id', 'default')
        use_memory = data.get('use_memory', True)
        
        if not message:
            return jsonify({"error": "message is required"}), 400
        
        memory_service = get_enhanced_memory_service()
        if memory_service:
            # Get enhanced context
            enhanced_prompt = memory_service.get_enhanced_context(
                message, persona_id, "chat"
            )
            
            # Here you would integrate with your AI service
            # For now, return the enhanced prompt for testing
            return jsonify({
                "status": "success",
                "enhanced_prompt": enhanced_prompt,
                "persona_id": persona_id,
                "memory_used": use_memory,
                "message": "Enhanced chat processing ready"
            })
        else:
            return jsonify({"error": "Enhanced memory service not available"}), 503
        
    except Exception as e:
        logger.error(f"Enhanced chat failed: {e}")
        return jsonify({"error": str(e)}), 500

@enhanced_bp.route('/feedback', methods=['POST'])
def process_feedback():
    """Process user feedback with enhanced learning"""
    try:
        data = request.get_json() or {}
        message_id = data.get('message_id')
        feedback = data.get('feedback')  # 'yes' or 'no'
        message_content = data.get('message_content', '')
        user_query = data.get('user_query', '')
        
        if not all([message_id, feedback]):
            return jsonify({"error": "message_id and feedback are required"}), 400
        
        memory_service = get_enhanced_memory_service()
        if memory_service:
            result = memory_service.process_feedback(
                message_id, feedback, message_content, user_query
            )
            return jsonify({
                "status": "success",
                "feedback_processed": True,
                "insights": result
            })
        else:
            return jsonify({"error": "Enhanced memory service not available"}), 503
        
    except Exception as e:
        logger.error(f"Feedback processing failed: {e}")
        return jsonify({"error": str(e)}), 500

# Health endpoint for enhanced features
@enhanced_bp.route('/health/enhanced', methods=['GET'])
def enhanced_health():
    """Get enhanced system health status"""
    try:
        memory_service = get_enhanced_memory_service()
        if memory_service:
            # Get health from memory manager
            if hasattr(memory_service, 'memory_manager') and memory_service.memory_manager:
                if hasattr(memory_service.memory_manager, 'get_system_health'):
                    health_data = memory_service.memory_manager.get_system_health()
                else:
                    health_data = {'overall_status': 'basic', 'subsystems': {}}
            else:
                health_data = {'overall_status': 'fallback', 'subsystems': {}}
            
            return jsonify({
                "status": "healthy" if memory_service.enhanced_available else "degraded",
                "enhanced_memory": health_data,
                "features_available": {
                    "enhanced_memory": memory_service.enhanced_available,
                    "vector_search": health_data.get('subsystems', {}).get('vector_memory', False),
                    "memory_consolidation": health_data.get('subsystems', {}).get('consolidator', False),
                    "context_prediction": health_data.get('subsystems', {}).get('context_predictor', False),
                    "quality_control": health_data.get('subsystems', {}).get('quality_controller', False),
                    "background_processing": health_data.get('subsystems', {}).get('background_processor', False)
                },
                "timestamp": datetime.now().isoformat()
            })
        else:
            return jsonify({
                "status": "degraded",
                "enhanced_memory": {"overall_status": "unavailable"},
                "features_available": {
                    "enhanced_memory": False,
                    "vector_search": False,
                    "memory_consolidation": False,
                    "context_prediction": False,
                    "quality_control": False,
                    "background_processing": False
                },
                "message": "Enhanced memory service not available",
                "timestamp": datetime.now().isoformat()
            }), 503
        
    except Exception as e:
        logger.error(f"Enhanced health check failed: {e}")
        return jsonify({
            "status": "error",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500
