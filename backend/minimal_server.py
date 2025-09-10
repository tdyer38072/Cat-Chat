#!/usr/bin/env python3
"""
CAT CHAT Minimal Server - Connection Safe Version
Purpose: Start CAT CHAT with minimal dependencies and maximum compatibility
"""

import os
import sys
import logging
from pathlib import Path
from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime

# Setup basic logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Load environment
try:
    from dotenv import load_dotenv
    load_dotenv()
    logger.info("✅ Environment loaded")
except Exception as e:
    logger.warning(f"Environment loading failed: {e}")

def create_minimal_app():
    """Create minimal Flask app with basic functionality"""
    app = Flask(__name__)
    CORS(app, resources={r"/*": {"origins": "*"}})
    
    # Create directories
    Path("data").mkdir(exist_ok=True)
    Path("logs").mkdir(exist_ok=True)
    
    # Initialize services safely
    ai_service = None
    memory_service = None
    
    try:
        from services.ai_service import get_ai_service
        ai_service = get_ai_service()
        logger.info("✅ AI service initialized")
    except Exception as e:
        logger.warning(f"AI service failed: {e}")
    
    try:
        from services.memory_service import get_memory_service
        memory_service = get_memory_service()
        logger.info("✅ Memory service initialized")
    except Exception as e:
        logger.warning(f"Memory service failed: {e}")
    
    # Store services in app config
    app.config['AI_SERVICE'] = ai_service
    app.config['ENHANCED_MEMORY'] = memory_service
    
    # Basic routes
    @app.route('/')
    def home():
        return jsonify({
            "service": "CAT CHAT Minimal Server",
            "status": "running",
            "version": "3.0-minimal",
            "timestamp": datetime.now().isoformat(),
            "endpoints": {
                "health": "/api/health",
                "chat": "/api/chat",
                "status": "/api/status"
            }
        })
    
    @app.route('/api/health')
    def health():
        return jsonify({
            "status": "healthy",
            "ai_service": ai_service is not None,
            "memory_service": memory_service is not None,
            "timestamp": datetime.now().isoformat()
        })
    
    @app.route('/api/status')
    def status():
        return jsonify({
            "api_status": "active",
            "services": {
                "ai_service": ai_service is not None,
                "memory_service": memory_service is not None,
                "openai_available": bool(os.getenv('OPENAI_API_KEY')),
                "claude_available": bool(os.getenv('CLAUDE_API_KEY'))
            },
            "timestamp": datetime.now().isoformat()
        })
    
    @app.route('/api/chat', methods=['POST'])
    def chat():
        """Minimal chat endpoint"""
        try:
            data = request.get_json() or {}
            message = data.get('message', '').strip()
            
            if not message:
                return jsonify({"error": "No message provided"}), 400
            
            # Try AI service
            if ai_service:
                try:
                    response_data = ai_service.generate_response(
                        prompt=message,
                        persona_id=data.get('persona_id', 'default'),
                        user_id=data.get('user_id', 'default')
                    )
                    
                    return jsonify({
                        "response": response_data.get('response', 'No response'),
                        "message": response_data.get('response', 'No response'),
                        "model_used": response_data.get('model', 'unknown'),
                        "service": response_data.get('service', 'unknown'),
                        "timestamp": datetime.now().isoformat()
                    })
                    
                except Exception as e:
                    logger.error(f"AI service error: {e}")
                    return jsonify({
                        "response": f"AI service error: {str(e)}",
                        "message": f"AI service error: {str(e)}",
                        "error": str(e)
                    }), 500
            else:
                # Fallback response
                return jsonify({
                    "response": f"AI services not available. Your message was: {message}",
                    "message": f"AI services not available. Your message was: {message}",
                    "service": "fallback"
                })
                
        except Exception as e:
            logger.error(f"Chat error: {e}")
            return jsonify({
                "error": str(e),
                "message": "Chat processing failed"
            }), 500
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "error": "Endpoint not found",
            "available_endpoints": ["/", "/api/health", "/api/status", "/api/chat"]
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            "error": "Internal server error",
            "message": "Check server logs"
        }), 500
    
    logger.info("✅ Minimal Flask app created successfully")
    return app

def main():
    """Main startup function"""
    try:
        print("🚀 Starting CAT CHAT Minimal Server...")
        print("=" * 50)
        
        # Change to backend directory
        os.chdir(Path(__file__).parent)
        
        # Create app
        app = create_minimal_app()
        
        # Get configuration
        host = os.getenv('HOST', '127.0.0.1')
        port = int(os.getenv('PORT', 5000))
        debug = os.getenv('DEBUG', 'False').lower() == 'true'
        
        print(f"Server: http://{host}:{port}")
        print(f"Health: http://{host}:{port}/api/health")
        print(f"Chat: http://{host}:{port}/api/chat")
        print("=" * 50)
        print("Server starting...")
        
        # Start server
        app.run(
            host=host,
            port=port,
            debug=debug,
            threaded=True
        )
        
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Server startup failed: {e}")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()
