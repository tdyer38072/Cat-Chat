#!/usr/bin/env python3
"""
CAT CHAT Production Application - CONNECTION SAFE VERSION
Clean modular architecture with graceful fallbacks for all missing dependencies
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
    """Application factory pattern with connection safety"""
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
    
    # Initialize core services with graceful fallbacks
    logger.info("🚀 Initializing CAT CHAT services...")
    
    # Memory service
    try:
        from services.memory_service import get_memory_service
        app.config['ENHANCED_MEMORY'] = get_memory_service(user_id='default')
        logger.info("✅ Memory service registered")
    except Exception as e:
        logger.warning(f"⚠️ Memory service failed: {e}")
        app.config['ENHANCED_MEMORY'] = None
    
    # AI service  
    try:
        from services.ai_service import get_ai_service
        app.config['AI_SERVICE'] = get_ai_service()
        logger.info("✅ AI service registered")
    except Exception as e:
        logger.warning(f"⚠️ AI service failed: {e}")
        app.config['AI_SERVICE'] = None
    
    # Register core blueprints with safe imports
    logger.info("📡 Registering API blueprints...")
    
    # Health routes (essential)
    try:
        from api.health_routes import health_bp
        app.register_blueprint(health_bp, url_prefix='/api')
        logger.info("✅ Health routes registered")
    except ImportError as e:
        logger.warning(f"⚠️ Health routes not available: {e}")
        # Create basic health endpoint
        @app.route('/api/health')
        def basic_health():
            return jsonify({
                "status": "healthy",
                "timestamp": datetime.now().isoformat(),
                "basic_mode": True
            })
    
    # Chat routes (essential)
    try:
        from api.chat_routes import chat_bp
        app.register_blueprint(chat_bp, url_prefix='/api')
        logger.info("✅ Chat routes registered")
    except ImportError as e:
        logger.warning(f"⚠️ Chat routes not available: {e}")
        # Create basic chat endpoint
        @app.route('/api/chat', methods=['POST'])
        def basic_chat():
            try:
                data = request.get_json() or {}
                message = data.get('message', '').strip()
                
                if not message:
                    return jsonify({"error": "No message provided"}), 400
                
                ai_service = app.config.get('AI_SERVICE')
                if ai_service:
                    response_data = ai_service.generate_response(
                        prompt=message,
                        persona_id=data.get('persona_id', 'default'),
                        user_id=data.get('user_id', 'default')
                    )
                    return jsonify({
                        "response": response_data.get('response', 'No response'),
                        "message": response_data.get('response', 'No response'),
                        "model_used": response_data.get('model', 'unknown'),
                        "timestamp": datetime.now().isoformat()
                    })
                else:
                    return jsonify({
                        "response": f"Basic chat mode. Your message: {message}",
                        "message": f"Basic chat mode. Your message: {message}",
                        "service": "basic"
                    })
            except Exception as e:
                return jsonify({"error": str(e)}), 500
    
    # Optional routes (non-essential)
    optional_routes = [
        ('api.memory_routes', 'memory_bp', '/api/memory', 'Memory routes'),
        ('api.persona_routes', 'persona_bp', '/api/personas', 'Persona routes'),
        ('api.theme_routes', 'theme_bp', '/api/themes', 'Theme routes'),
        ('api.settings_routes', 'settings_bp', '/api/settings', 'Settings routes'),
        ('api.feedback_routes', 'feedback_bp', '/api/feedback', 'Feedback routes'),
    ]
    
    for module_name, blueprint_name, url_prefix, description in optional_routes:
        try:
            module = __import__(module_name, fromlist=[blueprint_name])
            blueprint = getattr(module, blueprint_name)
            app.register_blueprint(blueprint, url_prefix=url_prefix)
            logger.info(f"✅ {description} registered")
        except ImportError:
            logger.debug(f"⚠️ {description} not available (optional)")
        except Exception as e:
            logger.warning(f"⚠️ {description} failed: {e}")
    
    # Root endpoint
    @app.route('/')
    def root():
        """Root endpoint with basic service info"""
        enhanced_memory = app.config.get('ENHANCED_MEMORY')
        ai_service = app.config.get('AI_SERVICE')
        
        return jsonify({
            "service": "CAT CHAT Production API",
            "version": "3.0-connection-safe",
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "services": {
                "memory_service": enhanced_memory is not None,
                "ai_service": ai_service is not None,
                "openai_available": bool(os.getenv('OPENAI_API_KEY')),
                "claude_available": bool(os.getenv('CLAUDE_API_KEY'))
            },
            "endpoints": {
                "health": "/api/health",
                "chat": "/api/chat",
                "status": "/api/status"
            }
        })
    
    @app.route('/api/status')
    def api_status():
        """API status endpoint"""
        enhanced_memory = app.config.get('ENHANCED_MEMORY')
        ai_service = app.config.get('AI_SERVICE')
        
        return jsonify({
            "api_status": "active",
            "services": {
                "enhanced_memory": enhanced_memory is not None,
                "ai_service": ai_service is not None,
                "openai_available": bool(os.getenv('OPENAI_API_KEY')),
                "claude_available": bool(os.getenv('CLAUDE_API_KEY'))
            },
            "features": {
                "chat": True,
                "memory": enhanced_memory is not None,
                "basic_functionality": True
            },
            "architecture": "connection_safe_modular",
            "timestamp": datetime.now().isoformat()
        })
    
    # Frontend serving
    @app.route('/<path:path>')
    def serve_frontend(path):
        """Serve frontend files"""
        frontend_dist = Path('../frontend/dist')
        if frontend_dist.exists():
            file_path = frontend_dist / path
            if file_path.exists() and file_path.is_file():
                return file_path.read_text(encoding='utf-8')
        
        # Fallback to index.html for SPA routing
        index_path = frontend_dist / 'index.html'
        if index_path.exists():
            return index_path.read_text(encoding='utf-8')
        
        return jsonify({"error": "Frontend not available"}), 404
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "error": "Endpoint not found",
            "available_endpoints": ["/", "/api/health", "/api/status", "/api/chat"],
            "message": "Check available endpoints list"
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Internal server error: {error}")
        return jsonify({
            "error": "Internal server error",
            "message": "Check server logs for details"
        }), 500
    
    # Service status summary
    with app.app_context():
        enhanced_memory = app.config.get('ENHANCED_MEMORY')
        ai_service = app.config.get('AI_SERVICE')
        
        logger.info(f"🎯 Service Status Summary:")
        logger.info(f"   Memory Service: {'Active' if enhanced_memory else 'Unavailable'}")
        logger.info(f"   AI Service: {'Active' if ai_service else 'Unavailable'}")
        logger.info(f"   OpenAI: {'Available' if os.getenv('OPENAI_API_KEY') else 'No API Key'}")
        logger.info(f"   Claude: {'Available' if os.getenv('CLAUDE_API_KEY') else 'No API Key'}")
    
    logger.info("✅ CAT CHAT Production App initialized successfully")
    return app


if __name__ == "__main__":
    # Create app instance
    app = create_app()
    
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
        print(f"\n🌐 CAT CHAT Server starting...")
        print(f"   URL: http://{host}:{port}")
        print(f"   Health: http://{host}:{port}/api/health")
        print(f"   Chat: http://{host}:{port}/api/chat")
        print(f"   Press Ctrl+C to stop")
        print("=" * 50)
        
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
        input("Press Enter to exit...")
