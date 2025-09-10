#!/usr/bin/env python3
"""
Mobile-Optimized API Routes for CAT CHAT
Provides mobile-specific endpoints for better performance and mobile UX
Location: backend/api/mobile_routes.py
"""

from flask import Blueprint, request, jsonify, current_app
import logging
from datetime import datetime
import gzip
import json
import base64
from typing import Dict, List, Any
import time

logger = logging.getLogger(__name__)

# Create Mobile Blueprint
mobile_bp = Blueprint('mobile', __name__, url_prefix='/api/mobile')

# Mobile optimization settings
MAX_BATCH_SIZE = 10
COMPRESSION_THRESHOLD = 1024  # Compress responses > 1KB
MOBILE_TIMEOUT = 15  # Shorter timeout for mobile

class MobileResponseOptimizer:
    """Optimizes API responses for mobile consumption"""
    
    @staticmethod
    def compress_response(data: dict) -> dict:
        """Compress large responses for mobile data efficiency"""
        json_str = json.dumps(data)
        
        if len(json_str) > COMPRESSION_THRESHOLD:
            compressed = gzip.compress(json_str.encode('utf-8'))
            return {
                "compressed": True,
                "data": base64.b64encode(compressed).decode('utf-8'),
                "original_size": len(json_str),
                "compressed_size": len(compressed)
            }
        
        return {"compressed": False, "data": data}
    
    @staticmethod
    def minimize_response(full_response: dict, mobile_fields: List[str] = None) -> dict:
        """Return only mobile-relevant fields to reduce data usage"""
        if not mobile_fields:
            # Default mobile-optimized fields
            mobile_fields = [
                'response', 'persona_id', 'timestamp', 'success', 
                'audio_url', 'execution_id', 'conversation_id'
            ]
        
        return {
            field: full_response.get(field) 
            for field in mobile_fields 
            if field in full_response
        }

mobile_optimizer = MobileResponseOptimizer()

# === MOBILE CHAT ENDPOINTS ===

@mobile_bp.route('/health', methods=['GET'])
def mobile_health():
    """Mobile-specific health check with mobile capabilities"""
    try:
        return jsonify({
            "status": "healthy",
            "mobile_api": {
                "available": True,
                "optimization_enabled": True,
                "compression_enabled": True,
                "batch_requests": True,
                "offline_sync": True
            },
            "mobile_features": {
                "voice_conversations": True,
                "code_execution_viewer": True,
                "offline_storage": True,
                "push_notifications": True,
                "camera_integration": True,
                "background_sync": True
            },
            "limits": {
                "max_batch_size": MAX_BATCH_SIZE,
                "compression_threshold": COMPRESSION_THRESHOLD,
                "mobile_timeout": MOBILE_TIMEOUT
            },
            "timestamp": time.time()
        })
    except Exception as e:
        logger.error(f"Mobile health check failed: {e}")
        return jsonify({"status": "error", "error": str(e)}), 500

@mobile_bp.route('/chat', methods=['POST'])
def mobile_chat():
    """Mobile-optimized chat endpoint with compression and minimal response"""
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({"error": "Message required"}), 400
        
        # Get mobile-specific parameters
        compress_response = data.get('compress_response', True)
        minimal_response = data.get('minimal_response', True)
        
        # Use existing chat logic but optimize response
        from api.chat_routes import chat_bp
        
        # Process through existing chat system
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        ai_service = current_app.config.get('AI_SERVICE')
        
        message = data['message']
        persona_id = data.get('persona_id', 'daemon_girl')
        user_id = data.get('user_id', 'mobile_user')
        
        # Enhanced context (if available)
        enhanced_prompt = message
        if enhanced_memory:
            try:
                enhanced_prompt = enhanced_memory.get_enhanced_context(
                    message, persona_id, "mobile_chat"
                )
            except Exception as e:
                logger.warning(f"Mobile memory context failed: {e}")
        
        # Generate AI response
        ai_response = "I'm here to help on mobile!"
        model_used = "fallback"
        
        if ai_service:
            try:
                response_data = ai_service.generate_response(
                    prompt=enhanced_prompt,
                    persona_id=persona_id,
                    user_id=user_id
                )
                ai_response = response_data.get('response', ai_response)
                model_used = response_data.get('model', 'ai_service')
            except Exception as e:
                logger.error(f"AI service failed: {e}")
        
        # Store in memory
        conversation_id = None
        if enhanced_memory:
            try:
                result = enhanced_memory.add_conversation_turn(
                    user_message=message,
                    ai_response=ai_response,
                    user_id=user_id,
                    persona_id=persona_id,
                    metadata={
                        'model_used': model_used,
                        'platform': 'mobile',
                        'timestamp': datetime.now().isoformat()
                    }
                )
                conversation_id = result.get('user_entry_id')
            except Exception as e:
                logger.warning(f"Mobile memory storage failed: {e}")
        
        # Build response
        full_response = {
            "success": True,
            "response": ai_response,
            "persona_id": persona_id,
            "user_id": user_id,
            "model_used": model_used,
            "conversation_id": conversation_id,
            "platform": "mobile",
            "timestamp": datetime.now().isoformat()
        }
        
        # Apply mobile optimizations
        if minimal_response:
            mobile_response = mobile_optimizer.minimize_response(full_response)
        else:
            mobile_response = full_response
        
        if compress_response:
            final_response = mobile_optimizer.compress_response(mobile_response)
        else:
            final_response = {"compressed": False, "data": mobile_response}
        
        return jsonify(final_response)
        
    except Exception as e:
        logger.error(f"Mobile chat error: {e}")
        return jsonify({"error": str(e)}), 500

@mobile_bp.route('/batch', methods=['POST'])
def mobile_batch():
    """Process multiple mobile requests in a single API call"""
    try:
        data = request.get_json()
        if not data or 'requests' not in data:
            return jsonify({"error": "Requests array required"}), 400
        
        requests = data['requests']
        if len(requests) > MAX_BATCH_SIZE:
            return jsonify({
                "error": f"Too many requests. Max: {MAX_BATCH_SIZE}"
            }), 400
        
        results = []
        for i, req in enumerate(requests):
            try:
                # Process each request based on type
                req_type = req.get('type', 'chat')
                req_data = req.get('data', {})
                
                if req_type == 'chat':
                    # Use mobile chat endpoint logic
                    result = process_mobile_chat_request(req_data)
                elif req_type == 'voice_synthesize':
                    result = process_mobile_voice_request(req_data)
                elif req_type == 'memory_search':
                    result = process_mobile_memory_request(req_data)
                else:
                    result = {"error": f"Unknown request type: {req_type}"}
                
                results.append({
                    "index": i,
                    "type": req_type,
                    "success": "error" not in result,
                    "result": result
                })
                
            except Exception as e:
                results.append({
                    "index": i,
                    "type": req.get('type', 'unknown'),
                    "success": False,
                    "error": str(e)
                })
        
        return jsonify({
            "success": True,
            "batch_results": results,
            "processed_count": len(results),
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Mobile batch error: {e}")
        return jsonify({"error": str(e)}), 500

# === MOBILE SYNC ENDPOINTS ===

@mobile_bp.route('/sync/conversations', methods=['POST'])
def sync_conversations():
    """Sync conversations between mobile and server"""
    try:
        data = request.get_json()
        user_id = data.get('user_id', 'mobile_user')
        last_sync = data.get('last_sync_timestamp')
        mobile_conversations = data.get('conversations', [])
        
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        if not enhanced_memory:
            return jsonify({"error": "Memory service unavailable"}), 503
        
        # Get server conversations since last sync
        server_conversations = []
        if last_sync:
            try:
                server_conversations = enhanced_memory.get_conversation_context(
                    user_id=user_id,
                    since_timestamp=last_sync,
                    limit=100
                )
            except Exception as e:
                logger.warning(f"Failed to get server conversations: {e}")
        
        # Process mobile conversations (upload to server)
        uploaded_count = 0
        for mobile_conv in mobile_conversations:
            try:
                enhanced_memory.add_conversation_turn(
                    user_message=mobile_conv.get('user_message', ''),
                    ai_response=mobile_conv.get('ai_response', ''),
                    user_id=user_id,
                    persona_id=mobile_conv.get('persona_id', 'default'),
                    metadata={
                        'platform': 'mobile',
                        'mobile_sync': True,
                        'original_timestamp': mobile_conv.get('timestamp')
                    }
                )
                uploaded_count += 1
            except Exception as e:
                logger.warning(f"Failed to upload mobile conversation: {e}")
        
        return jsonify({
            "success": True,
            "sync_result": {
                "server_conversations": len(server_conversations),
                "uploaded_conversations": uploaded_count,
                "sync_timestamp": datetime.now().isoformat(),
                "conversations": server_conversations[:50]  # Limit for mobile
            }
        })
        
    except Exception as e:
        logger.error(f"Mobile sync error: {e}")
        return jsonify({"error": str(e)}), 500

@mobile_bp.route('/sync/status', methods=['GET'])
def sync_status():
    """Get mobile sync status"""
    try:
        user_id = request.args.get('user_id', 'mobile_user')
        
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        if not enhanced_memory:
            return jsonify({"error": "Memory service unavailable"}), 503
        
        # Get conversation count and last activity
        try:
            recent_conversations = enhanced_memory.get_conversation_context(
                user_id=user_id,
                hours=24,
                limit=10
            )
            
            last_activity = None
            if recent_conversations:
                last_activity = recent_conversations[0].get('timestamp')
            
            return jsonify({
                "success": True,
                "sync_status": {
                    "user_id": user_id,
                    "total_conversations_24h": len(recent_conversations),
                    "last_activity": last_activity,
                    "server_timestamp": datetime.now().isoformat(),
                    "sync_available": True
                }
            })
            
        except Exception as e:
            logger.error(f"Error getting sync status: {e}")
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
        
    except Exception as e:
        logger.error(f"Mobile sync status error: {e}")
        return jsonify({"error": str(e)}), 500

# === MOBILE VOICE ENDPOINTS ===

@mobile_bp.route('/voice/conversation', methods=['POST'])
def mobile_voice_conversation():
    """Mobile-optimized voice conversation"""
    try:
        # Handle multipart form data for audio upload
        if 'audio' not in request.files:
            return jsonify({"error": "Audio file required"}), 400
        
        # Get form parameters
        session_id = request.form.get('session_id', f"mobile_voice_{int(time.time())}")
        persona_id = request.form.get('persona_id', 'daemon_girl')
        user_id = request.form.get('user_id', 'mobile_user')
        compress_audio = request.form.get('compress_audio', 'true').lower() == 'true'
        
        # Use existing voice conversation system
        from api.voice_routes import conversation_manager
        
        audio_file = request.files['audio']
        audio_data = audio_file.read()
        
        # Process voice conversation
        result = conversation_manager.process_voice_input(
            audio_data=audio_data,
            session_id=session_id,
            persona_id=persona_id,
            user_id=user_id
        )
        
        if "error" in result:
            return jsonify(result), 500
        
        # Mobile-optimize the response
        mobile_result = {
            "success": True,
            "transcript": result.get("transcript"),
            "ai_response": result.get("ai_response"),
            "audio_url": result.get("audio_url"),
            "tts_method": result.get("tts_method"),
            "session_id": session_id,
            "persona": persona_id,
            "timestamp": result.get("timestamp")
        }
        
        return jsonify(mobile_result)
        
    except Exception as e:
        logger.error(f"Mobile voice conversation error: {e}")
        return jsonify({"error": str(e)}), 500

# === HELPER FUNCTIONS ===

def process_mobile_chat_request(req_data):
    """Process a chat request for batch processing"""
    try:
        # Simplified version of mobile_chat logic
        message = req_data.get('message', '')
        persona_id = req_data.get('persona_id', 'daemon_girl')
        
        # Basic AI response (simplified for batch)
        ai_service = current_app.config.get('AI_SERVICE')
        if ai_service:
            response_data = ai_service.generate_response(
                prompt=message,
                persona_id=persona_id,
                user_id='batch_user'
            )
            return {"response": response_data.get('response', 'Hello from mobile batch!')}
        else:
            return {"response": "Mobile batch response"}
            
    except Exception as e:
        return {"error": str(e)}

def process_mobile_voice_request(req_data):
    """Process a voice synthesis request for batch processing"""
    try:
        text = req_data.get('text', '')
        # Return audio URL or placeholder
        return {"audio_url": f"/api/voice/audio/batch_{int(time.time())}.wav"}
    except Exception as e:
        return {"error": str(e)}

def process_mobile_memory_request(req_data):
    """Process a memory search request for batch processing"""
    try:
        query = req_data.get('query', '')
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if enhanced_memory:
            # Simplified memory search
            results = enhanced_memory.search_memories(query, limit=5)
            return {"memories": results[:3]}  # Limit for mobile
        else:
            return {"memories": []}
            
    except Exception as e:
        return {"error": str(e)}

# Register blueprint
def register_mobile_routes(app):
    """Register mobile routes with Flask app"""
    app.register_blueprint(mobile_bp)
    logger.info("✅ Mobile-optimized routes registered")
