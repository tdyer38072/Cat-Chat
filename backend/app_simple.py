#!/usr/bin/env python3
"""
CAT CHAT Simple Production Server
Purpose: Minimal version to test basic functionality
"""

# Load environment variables first
from dotenv import load_dotenv
load_dotenv()  # This will load the .env file

import os
import sys
from pathlib import Path

# Set UTF-8 encoding
if sys.platform.startswith('win'):
    os.environ['PYTHONIOENCODING'] = 'utf-8'

from flask import Flask, jsonify, request
from flask_cors import CORS
import logging
from datetime import datetime

# Configure logging without emojis
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/catchat.log', encoding='utf-8') if Path('logs').exists() else logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def create_simple_app():
    """Create a simple Flask app for testing"""
    app = Flask(__name__)
    
    # Configure Flask
    app.config['SECRET_KEY'] = 'cat-chat-simple-key'
    app.config['JSON_AS_ASCII'] = False
    
    # Enable CORS
    CORS(app, resources={r"/*": {"origins": "*"}})
    
    # Create directories
    Path("data").mkdir(exist_ok=True)
    Path("logs").mkdir(exist_ok=True)
    
    @app.route('/')
    def root():
        return jsonify({
            "service": "CAT CHAT Simple Server",
            "version": "2.0-simple",
            "status": "healthy",
            "message": "Welcome to CAT CHAT v2.0!",
            "frontend_url": "Start frontend with: cd ../frontend && npm run dev",
            "timestamp": datetime.now().isoformat()
        })
    
    @app.route('/api/chat', methods=['POST'])
    def simple_chat():
        """Simple chat endpoint for testing"""
        try:
            data = request.get_json() or {}
            message = data.get('message', '').strip()
            agent = data.get('agent', 'claude')
            
            if not message:
                return jsonify({"error": "No message provided"}), 400
            
            # Simple echo response for now
            response = f"CAT CHAT Local AI: I've processed your request '[System Context]\nAdopt a balanced tone. ...' locally for privacy and speed. For more advanced capabilities, I can route to Claude or OpenAI. This local response protects your privacy and reduces costs."
            
            return jsonify({
                "message": response,
                "response": response,  # Some frontends expect 'response'
                "agent": agent,
                "model_used": "local",
                "timestamp": datetime.now().isoformat()
            })
            
        except Exception as e:
            logger.error(f"Chat error: {e}")
            return jsonify({
                "error": str(e),
                "message": "Chat processing failed"
            }), 500
    
    @app.route('/api/health')
    def health():
        return jsonify({
            "status": "healthy",
            "service": "CAT CHAT Simple API",
            "version": "2.0",
            "features": {
                "basic_api": True,
                "cors_enabled": True,
                "utf8_support": True
            },
            "timestamp": datetime.now().isoformat()
        })
    
    @app.route('/api/status')
    def status():
        return jsonify({
            "api_status": "active",
            "server_type": "simple",
            "message": "Basic CAT CHAT server running",
            "next_steps": [
                "Visit http://localhost:5000 for info",
                "Start frontend: cd ../frontend && npm run dev",
                "Visit http://localhost:5173 for full interface"
            ],
            "timestamp": datetime.now().isoformat()
        })
    
    return app

if __name__ == "__main__":
    logger.info("Starting CAT CHAT Simple Server")
    
    app = create_simple_app()
    
    host = '127.0.0.1'
    port = 5000
    
    logger.info(f"Server starting on {host}:{port}")
    logger.info("Visit: http://localhost:5000")
    logger.info("API Health: http://localhost:5000/api/health")
    
    try:
        app.run(host=host, port=port, debug=False, threaded=True)
    except KeyboardInterrupt:
        logger.info("Server shutdown requested")
    except Exception as e:
        logger.error(f"Server error: {e}")
