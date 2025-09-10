#!/usr/bin/env python3
"""
CAT CHAT Production Application with Collaboration
Clean modular architecture with enhanced memory integration + Real-time collaboration
"""

# Load environment variables first
from dotenv import load_dotenv
load_dotenv()  # This will load the .env file

from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import os
from pathlib import Path
from datetime import datetime

# Configure logging first with UTF-8 encoding
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/catchat.log', encoding='utf-8') if Path('logs').exists() else logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def create_app():
    """Application factory pattern with collaboration features"""
    app = Flask(__name__)
    
    # Configure Flask
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'cat-chat-secret-key-2025')
    app.config['JSON_AS_ASCII'] = False
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max upload
    
    # Enable CORS for all routes
    CORS(app, resources={r"/*": {"origins": "*"}})
    
    # Create necessary directories
    Path("data").mkdir(exist_ok=True)
    Path("logs").mkdir(exist_ok=True)
    
    # Initialize core services
    logger.info("🚀 Initializing CAT CHAT services...")
    
    try:
        from services.memory_service import get_memory_service
        app.config['ENHANCED_MEMORY'] = get_memory_service(user_id='default')
        logger.info("✅ Secure memory service registered")
    except Exception as e:
        logger.error(f"❌ Secure memory service failed: {e}")
        app.config['ENHANCED_MEMORY'] = None
    
    try:
        from services.ai_service import get_ai_service
        app.config['AI_SERVICE'] = get_ai_service()
        logger.info("✅ AI service registered")
    except Exception as e:
        logger.error(f"❌ AI service failed: {e}")
        app.config['AI_SERVICE'] = None
    
    # Initialize scalability & performance features (Priority 2)
    logger.info("⚡ Initializing scalability & performance features...")
    
    try:
        from async_task_queue import get_task_queue
        task_queue = get_task_queue()
        app.config['TASK_QUEUE'] = task_queue
        logger.info("✅ Async task queue initialized")
    except Exception as e:
        logger.error(f"❌ Async task queue failed: {e}")
        app.config['TASK_QUEUE'] = None
    
    try:
        from optimized_database import get_database_manager
        db_manager = get_database_manager()
        app.config['DATABASE_MANAGER'] = db_manager
        logger.info("✅ Optimized database manager initialized")
    except Exception as e:
        logger.error(f"❌ Database manager failed: {e}")
        app.config['DATABASE_MANAGER'] = None
    
    try:
        from resource_monitor import get_resource_monitor
        resource_monitor = get_resource_monitor()
        app.config['RESOURCE_MONITOR'] = resource_monitor
        logger.info("✅ Resource monitor initialized")
    except Exception as e:
        logger.error(f"❌ Resource monitor failed: {e}")
        app.config['RESOURCE_MONITOR'] = None
    
    # Initialize collaboration features
    logger.info("🤝 Initializing collaboration features...")
    
    try:
        from enterprise_brain.hierarchical_brain_manager import HierarchicalBrainManager
        hierarchical_brain = HierarchicalBrainManager(
            company_id=os.getenv('COMPANY_ID', 'default_company'),
            memory_manager=app.config.get('ENHANCED_MEMORY')
        )
        app.config['HIERARCHICAL_BRAIN'] = hierarchical_brain
        logger.info("✅ Hierarchical Brain Manager initialized")
    except Exception as e:
        logger.error(f"❌ Hierarchical Brain Manager failed: {e}")
        app.config['HIERARCHICAL_BRAIN'] = None
    
    try:
        from enterprise_brain.collaboration_engine import CollaborationEngine
        from websocket_integration import initialize_websocket_integration
        
        # Initialize WebSocket integration first
        ws_manager = initialize_websocket_integration(app)
        
        if ws_manager and ws_manager.socketio:
            # Create collaboration engine with WebSocket support
            collaboration_engine = CollaborationEngine(
                socketio=ws_manager.socketio,
                hierarchical_brain=app.config.get('HIERARCHICAL_BRAIN')
            )
            app.config['COLLABORATION_ENGINE'] = collaboration_engine
            
            # Link collaboration engine to WebSocket manager
            ws_manager.set_collaboration_engine(collaboration_engine)
            ws_manager.set_hierarchical_brain(app.config.get('HIERARCHICAL_BRAIN'))
            
            logger.info("✅ Collaboration Engine with WebSocket initialized")
        else:
            logger.warning("⚠️ WebSocket unavailable, collaboration limited to REST API")
            app.config['COLLABORATION_ENGINE'] = None
    except Exception as e:
        logger.error(f"❌ Collaboration Engine failed: {e}")
        app.config['COLLABORATION_ENGINE'] = None
    
    # **FIXED: Initialize plugin router first**
    logger.info("🔌 Initializing plugin router...")
    try:
        from plugin_router import initialize_router
        plugin_router = initialize_router(
            memory_manager=app.config.get('ENHANCED_MEMORY'),
            plugin_loader=None  # Will be added later if needed
        )
        app.config['PLUGIN_ROUTER'] = plugin_router
        logger.info("✅ Plugin router initialized")
    except Exception as e:
        logger.warning(f"Plugin router initialization failed: {e}")
        app.config['PLUGIN_ROUTER'] = None
    
    # Register core blueprints
    logger.info("📡 Registering API blueprints...")
    
    try:
        from api.health_routes import health_bp
        app.register_blueprint(health_bp, url_prefix='/api')
        logger.info("✅ Health routes registered")
    except ImportError as e:
        logger.warning(f"Health routes not available: {e}")
    
    try:
        from api.chat_routes import chat_bp
        app.register_blueprint(chat_bp, url_prefix='/api')
        logger.info("✅ Chat routes registered")
    except ImportError as e:
        logger.warning(f"Chat routes not available: {e}")
    
    try:
        from api.enhanced_routes import enhanced_bp
        app.register_blueprint(enhanced_bp)  # Has its own /api prefix
        logger.info("✅ Enhanced routes registered")
    except ImportError as e:
        logger.warning(f"Enhanced routes not available: {e}")
    
    try:
        from api.memory_routes import memory_bp
        app.register_blueprint(memory_bp, url_prefix='/api/memory')
        logger.info("✅ Memory routes registered")
    except ImportError as e:
        logger.warning(f"Memory routes not available: {e}")
    
    try:
        from api.persona_routes import persona_bp
        app.register_blueprint(persona_bp, url_prefix='/api/personas')
        logger.info("✅ Persona routes registered")
    except ImportError as e:
        logger.warning(f"Persona routes not available: {e}")
    
    try:
        from api.theme_routes import theme_bp
        app.register_blueprint(theme_bp, url_prefix='/api/themes')
        logger.info("✅ Theme routes registered")
    except ImportError as e:
        logger.warning(f"Theme routes not available: {e}")
    
    try:
        from api.settings_routes import settings_bp
        app.register_blueprint(settings_bp, url_prefix='/api/settings')
        logger.info("✅ Settings routes registered")
    except ImportError as e:
        logger.warning(f"Settings routes not available: {e}")
    
    try:
        from api.feedback_routes import feedback_bp
        app.register_blueprint(feedback_bp, url_prefix='/api/feedback')
        logger.info("✅ Feedback routes registered")
    except ImportError as e:
        logger.warning(f"Feedback routes not available: {e}")
    
    # **NEW: Register plugin routes**
    try:
        from plugin_router import plugin_bp
        app.register_blueprint(plugin_bp, url_prefix='/api')
        logger.info("✅ Plugin routes registered at /api/plugin")
    except ImportError as e:
        logger.warning(f"Plugin routes not available: {e}")
    
    try:
        from api.security_routes import security_bp
        app.register_blueprint(security_bp, url_prefix='/api/security')
        logger.info("✅ Security routes registered")
    except ImportError as e:
        logger.warning(f"Security routes not available: {e}")
    
    # Register comprehensive bot system routes
    try:
        from api.comprehensive_bot_routes import comprehensive_bot_bp
        app.register_blueprint(comprehensive_bot_bp, url_prefix='/api/bot')
        logger.info("✅ Comprehensive Bot System routes registered")
    except ImportError as e:
        logger.warning(f"Comprehensive Bot System routes not available: {e}")
    
    # Also keep consolidated bot routes for backwards compatibility
    try:
        from api.consolidated_bot_routes import consolidated_bot_bp
        app.register_blueprint(consolidated_bot_bp, url_prefix='/api/legacy-bot')
        logger.info("✅ Legacy Bot System routes registered")
    except ImportError as e:
        logger.warning(f"Legacy Bot System routes not available: {e}")
    
    # Register collaboration blueprints
    try:
        from api.collaboration_routes import collaboration_bp
        app.register_blueprint(collaboration_bp, url_prefix='/api/collaboration')
        logger.info("✅ Collaboration routes registered")
    except ImportError as e:
        logger.warning(f"Collaboration routes not available: {e}")
    
    # Register scalability & performance blueprints (Priority 2)
    try:
        from api.queue_routes import queue_bp
        app.register_blueprint(queue_bp)  # Has its own /api/queue prefix
        logger.info("✅ Async queue routes registered")
    except ImportError as e:
        logger.warning(f"Queue routes not available: {e}")
    
    try:
        from api.monitoring_routes import monitoring_bp
        app.register_blueprint(monitoring_bp)  # Has its own /api/monitoring prefix
        logger.info("✅ Resource monitoring routes registered")
    except ImportError as e:
        logger.warning(f"Monitoring routes not available: {e}")
    
    # Register Firelane Builder routes
    try:
        from api.firelane_routes import firelane_bp
        app.register_blueprint(firelane_bp)  # Has its own /api/firelane prefix
        logger.info("✅ Firelane Builder routes registered")
    except ImportError as e:
        logger.warning(f"Firelane Builder routes not available: {e}")
    
    # Register Multi-Modal AI routes
    try:
        from api.multimodal_routes import multimodal_bp
        app.register_blueprint(multimodal_bp)  # Has its own /api/multimodal prefix
        logger.info("✅ Multi-Modal AI routes registered")
    except ImportError as e:
        logger.warning(f"Multi-Modal AI routes not available: {e}")
    
    # Register Voice Conversation routes
    try:
        from api.voice_routes import voice_bp
        app.register_blueprint(voice_bp)  # Has its own /api/voice prefix
        logger.info("✅ Voice conversation routes registered")
    except ImportError as e:
        logger.warning(f"Voice conversation routes not available: {e}")
    
    # Register Code Execution routes
    try:
        from api.code_execution_routes import code_bp
        app.register_blueprint(code_bp)  # Has its own /api/code prefix
        logger.info("✅ Code execution routes registered")
    except ImportError as e:
        logger.warning(f"Code execution routes not available: {e}")
    
    # Root endpoints with collaboration info
    @app.route('/')
    def root():
        """Root endpoint with collaboration features"""
        collaboration_engine = app.config.get('COLLABORATION_ENGINE')
        hierarchical_brain = app.config.get('HIERARCHICAL_BRAIN')
        websocket_manager = app.config.get('WEBSOCKET_MANAGER')
        
        endpoints = {
            "health": "/api/health",
            "enhanced_health": "/api/health/enhanced",
            "tools_health": "/api/health/tools",
            "autopilot_health": "/api/health/autopilot", 
            "chat": "/api/chat",
            "themes": "/api/themes",
            "personas": "/api/personas", 
            "memory_search": "/api/memory/search",
            "memory_analytics": "/api/memory/analytics",
            "security_unlock": "/api/security/unlock",
            "security_status": "/api/security/status",
            "security_backup": "/api/security/backup",
            # Comprehensive Bot System endpoints
            "bot_health": "/api/bot/health",
            "oh_shit_button": "/api/bot/emergency/oh-shit-button",
            "bot_status": "/api/bot/bots/status",
            "start_bot": "/api/bot/bots/{bot_id}/start",
            "execute_bot": "/api/bot/bots/{bot_id}/execute",
            "execute_by_capability": "/api/bot/capabilities/{capability}/execute",
            "list_capabilities": "/api/bot/capabilities",
            "security_check_content": "/api/bot/security/check-content",
            "helper_integrate_plugin": "/api/bot/helper/integrate-plugin",
            "media_generate_video": "/api/bot/media/generate-video",
            "legal_generate_document": "/api/bot/legal/generate-document",
            "builder_scaffold_project": "/api/bot/builder/scaffold-project",
            "commerce_create_listing": "/api/bot/commerce/create-listing",
            "automation_execute_workflow": "/api/bot/automation/execute-workflow",
            "data_convert": "/api/bot/data/convert",
            "agent_trigger": "/api/bot/agent/trigger",
            "monitoring_start": "/api/bot/monitoring/start",
            "monitoring_stop": "/api/bot/monitoring/stop",
            "analytics_usage": "/api/bot/analytics/usage",
            "system_shutdown": "/api/bot/system/shutdown",
            "system_restart": "/api/bot/system/restart",
            # Priority 2: Scalability & Performance endpoints
            "queue_health": "/api/queue/health",
            "queue_submit": "/api/queue/submit",
            "queue_stats": "/api/queue/stats",
            "monitoring_health": "/api/monitoring/health",
            "monitoring_performance": "/api/monitoring/performance",
            "monitoring_optimize": "/api/monitoring/optimize",
            # Firelane Builder endpoints
            "firelane_health": "/api/firelane/health",
            "firelane_plugins": "/api/firelane/plugins",
            "firelane_list": "/api/firelane/firelanes",
            "firelane_templates": "/api/firelane/templates",
            # Multi-Modal AI endpoints
            "multimodal_health": "/api/multimodal/health",
            "image_analyze": "/api/multimodal/image/analyze",
            "image_generate": "/api/multimodal/image/generate",
            "video_create": "/api/multimodal/video/create",
            # Voice conversation endpoints
            "voice_health": "/api/voice/health",
            "voice_conversation": "/api/voice/conversation",
            "voice_transcribe": "/api/voice/transcribe",
            "voice_synthesize": "/api/voice/synthesize",
            # Code execution endpoints
            "code_health": "/api/code/health",
            "code_execute": "/api/code/execute",
            "code_validate": "/api/code/validate",
            "code_languages": "/api/code/languages"
        }
        
        # Add collaboration endpoints if available
        if collaboration_engine:
            endpoints.update({
                "collaboration_health": "/api/collaboration/health",
                "workspaces": "/api/collaboration/workspaces",
                "knowledge_search": "/api/collaboration/knowledge/search",
                "collaboration_analytics": "/api/collaboration/analytics/collaboration",
                "knowledge_analytics": "/api/collaboration/analytics/knowledge"
            })
        
        # Get scalability service status
        task_queue = app.config.get('TASK_QUEUE')
        db_manager = app.config.get('DATABASE_MANAGER')
        resource_monitor = app.config.get('RESOURCE_MONITOR')
        
        return jsonify({
            "service": "CAT CHAT Production API with Scalability & Collaboration",
            "version": "1.13-scalability-enabled",
            "status": "healthy", 
            "local_ai_enabled": True,
            "collaboration_enabled": bool(collaboration_engine),
            "enterprise_features_enabled": bool(hierarchical_brain),
"websocket_enabled": bool(websocket_manager and websocket_manager.socketio),
            # Scalability features
            "async_processing_enabled": bool(task_queue),
            "optimized_database_enabled": bool(db_manager),
            "resource_monitoring_enabled": bool(resource_monitor),
            # Mobile & Cross-Platform features
            "mobile_api_enabled": True,
            "mobile_optimization_enabled": True,
            "offline_sync_enabled": True,
            "push_notifications_enabled": True,
            "cross_platform_support": True,
            "routing_strategy": "local-first with mobile optimization",
            "architecture": "cross_platform_microservice_ready",
            "timestamp": datetime.now().isoformat(),
            "endpoints": endpoints
        })
    
    @app.route('/api/status')
    def api_status():
        """API status endpoint with collaboration features"""
        enhanced_memory = app.config.get('ENHANCED_MEMORY')
        ai_service = app.config.get('AI_SERVICE')
        collaboration_engine = app.config.get('COLLABORATION_ENGINE')
        hierarchical_brain = app.config.get('HIERARCHICAL_BRAIN')
        websocket_manager = app.config.get('WEBSOCKET_MANAGER')
        
        return jsonify({
            "api_status": "active",
            "services": {
                "enhanced_memory": bool(enhanced_memory and enhanced_memory.enhanced_available),
                "ai_service": bool(ai_service),
                "collaboration_engine": bool(collaboration_engine),
                "hierarchical_brain": bool(hierarchical_brain),
                "websocket_manager": bool(websocket_manager),
                # Priority 2: Scalability services
                "task_queue": bool(app.config.get('TASK_QUEUE')),
                "database_manager": bool(app.config.get('DATABASE_MANAGER')),
                "resource_monitor": bool(app.config.get('RESOURCE_MONITOR')),
                "openai_available": bool(os.getenv('OPENAI_API_KEY')),
                "claude_available": bool(os.getenv('CLAUDE_API_KEY')),
                "consolidated_bot_system": True  # Always available since it's integrated
            },
            "features": {
                "chat": True,
                "memory": bool(enhanced_memory),
                "themes": True,
                "personas": True,
                "feedback_learning": bool(enhanced_memory),
                "real_time_collaboration": bool(collaboration_engine and websocket_manager),
                "enterprise_knowledge": bool(hierarchical_brain),
                "workspace_management": bool(collaboration_engine),
                "role_based_access": bool(hierarchical_brain),
                # Priority 2: Scalability features
                "async_task_processing": bool(app.config.get('TASK_QUEUE')),
                "optimized_database": bool(app.config.get('DATABASE_MANAGER')),
                "resource_monitoring": bool(app.config.get('RESOURCE_MONITOR')),
                "automatic_optimization": bool(app.config.get('RESOURCE_MONITOR')),
"performance_alerts": bool(app.config.get('RESOURCE_MONITOR')),
                # Mobile & Cross-Platform features
                "mobile_api": True,
                "mobile_chat_optimization": True,
                "mobile_voice_conversations": True,
                "offline_sync": True,
                "push_notifications": True,
                "mobile_batch_requests": True,
                "response_compression": True,
                "background_sync": True,
                # Comprehensive Bot System features
                "content_safety_guardian": True,
                "self_healing_helper": True,
                "emergency_restore_system": True,
                "oh_shit_button": True,
                "threat_monitoring": True,
                "automatic_backup": True,
                "fireclip_video_generation": True,
                "campfire_community_management": True,
                "legal_document_generation": True,
                "project_scaffolding": True,
                "marketplace_integration": True,
                "workflow_automation": True,
                "data_conversion": True,
                "autonomous_agents": True,
                "plugin_integration": True,
                "all_bot_categories": True
            },
            "collaboration_stats": {
                "active_workspaces": len(collaboration_engine.active_workspaces) if collaboration_engine else 0,
                "active_sessions": len(collaboration_engine.user_sessions) if collaboration_engine else 0,
                "knowledge_entries": len(hierarchical_brain.knowledge_entries) if hierarchical_brain else 0,
                "user_roles": len(hierarchical_brain.user_roles) if hierarchical_brain else 0
            },
            "architecture": "modular_blueprint_with_collaboration",
            "timestamp": datetime.now().isoformat()
        })
    
    @app.route('/api/collaboration/status')
    def collaboration_status():
        """Detailed collaboration status endpoint"""
        collaboration_engine = app.config.get('COLLABORATION_ENGINE')
        hierarchical_brain = app.config.get('HIERARCHICAL_BRAIN')
        websocket_manager = app.config.get('WEBSOCKET_MANAGER')
        
        status = {
            "collaboration_features_available": bool(collaboration_engine),
            "enterprise_features_available": bool(hierarchical_brain),
            "websocket_features_available": bool(websocket_manager and websocket_manager.socketio),
            "timestamp": datetime.now().isoformat()
        }
        
        if collaboration_engine:
            status["collaboration_stats"] = {
                "active_workspaces": len(collaboration_engine.active_workspaces),
                "active_sessions": len(collaboration_engine.user_sessions),
                "workspace_members": sum(len(members) for members in collaboration_engine.workspace_members.values()),
                "shared_conversations": sum(len(convs) for convs in collaboration_engine.shared_memories.values())
            }
        
        if hierarchical_brain:
            status["enterprise_stats"] = {
                "knowledge_entries": len(hierarchical_brain.knowledge_entries),
                "user_roles": len(hierarchical_brain.user_roles),
                "company_id": hierarchical_brain.company_id
            }
        
        if websocket_manager:
            status["websocket_stats"] = websocket_manager.get_websocket_stats()
        
        return jsonify(status)
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        collaboration_available = bool(app.config.get('COLLABORATION_ENGINE'))
        
        endpoints = [
            "/api/health",
            "/api/chat", 
            "/api/themes",
            "/api/personas",
            "/api/memory/search"
        ]
        
        if collaboration_available:
            endpoints.extend([
                "/api/collaboration/workspaces",
                "/api/collaboration/knowledge/search",
                "/api/collaboration/health"
            ])
        
        return jsonify({
            "error": "Endpoint not found",
            "available_endpoints": endpoints,
"collaboration_enabled": collaboration_available,
            "mobile_enabled": True
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Internal server error: {error}")
        return jsonify({
            "error": "Internal server error",
            "message": "Check server logs for details"
        }), 500
    
    # Health check for all services
    with app.app_context():
        enhanced_memory = app.config.get('ENHANCED_MEMORY')
        ai_service = app.config.get('AI_SERVICE')
        collaboration_engine = app.config.get('COLLABORATION_ENGINE')
        hierarchical_brain = app.config.get('HIERARCHICAL_BRAIN')
        websocket_manager = app.config.get('WEBSOCKET_MANAGER')
        
        # Get scalability services for status
        task_queue = app.config.get('TASK_QUEUE')
        db_manager = app.config.get('DATABASE_MANAGER')
        resource_monitor = app.config.get('RESOURCE_MONITOR')
        
        logger.info(f"🎯 Service Status Summary:")
        logger.info(f"   Enhanced Memory: {'Active' if enhanced_memory and enhanced_memory.enhanced_available else 'Basic/Fallback'}")
        logger.info(f"   AI Service: {'Active' if ai_service else 'Unavailable'}")
        logger.info(f"   Collaboration Engine: {'Active' if collaboration_engine else 'Unavailable'}")
        logger.info(f"   Hierarchical Brain: {'Active' if hierarchical_brain else 'Unavailable'}")
        logger.info(f"   WebSocket Manager: {'Active' if websocket_manager else 'Unavailable'}")
        # Priority 2: Scalability services status
        logger.info(f"   Async Task Queue: {'Active' if task_queue else 'Unavailable'}")
        logger.info(f"   Optimized Database: {'Active' if db_manager else 'Unavailable'}")
        logger.info(f"   Resource Monitor: {'Active' if resource_monitor else 'Unavailable'}")
        logger.info(f"   OpenAI: {'Available' if os.getenv('OPENAI_API_KEY') else 'No API Key'}")
        logger.info(f"   Claude: {'Available' if os.getenv('CLAUDE_API_KEY') else 'No API Key'}")
    
    logger.info("CAT CHAT Production App initialized successfully")
    return app


if __name__ == "__main__":
    # Create app instance
    app = create_app()
    
    # Register cleanup handlers for scalability services
    import atexit
    
    def cleanup_services():
        """Clean up scalability services on shutdown"""
        try:
            from async_task_queue import shutdown_task_queue
            shutdown_task_queue()
        except:
            pass
        
        try:
            from optimized_database import shutdown_database_manager
            shutdown_database_manager()
        except:
            pass
        
        try:
            from resource_monitor import shutdown_resource_monitor
            shutdown_resource_monitor()
        except:
            pass
        
        try:
            from enhanced_enterprise_brain import shutdown_enhanced_enterprise_brain
            shutdown_enhanced_enterprise_brain()
        except:
            pass
        
        logger.info("Scalability services cleanup completed")
    
    atexit.register(cleanup_services)
    
    # Get configuration
    host = os.getenv('HOST', '127.0.0.1')
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    
    logger.info(f"Starting CAT CHAT Production Server")
    logger.info(f"   Host: {host}")
    logger.info(f"   Port: {port}")
    logger.info(f"   Debug: {debug}")
    logger.info(f"   Environment: {'Development' if debug else 'Production'}")
    
    # Start server
    try:
        app.run(
            host=host,
            port=port,
            debug=debug,
            threaded=True
        )
    except KeyboardInterrupt:
        logger.info("Server shutdown requested")
    except Exception as e:
        logger.error(f"Server startup failed: {e}")
