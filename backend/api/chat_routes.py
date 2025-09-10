#!/usr/bin/env python3
"""
CAT CHAT v3.0 - Chat API Routes  
Purpose: Main chat endpoints for AI interactions
"""

from flask import Blueprint, request, jsonify, current_app
import logging
import json
from datetime import datetime

logger = logging.getLogger(__name__)

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/chat', methods=['POST'])
def chat():
    """Main chat endpoint"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        message = data.get('message', '').strip()
        if not message:
            return jsonify({'error': 'No message provided'}), 400
        
        # Get optional parameters
        persona_id = data.get('persona_id', 'default')
        agent = data.get('agent', 'auto')
        user_id = data.get('user_id', 'default')
        use_memory = data.get('use_memory', True)
        max_tokens = data.get('max_tokens', 1000)
        temperature = data.get('temperature', 0.7)
        
        # Get AI service
        ai_service = current_app.config.get('AI_SERVICE')
        if not ai_service:
            return jsonify({
                'error': 'AI service not available',
                'message': 'AI service is not properly configured. Please check your API keys.',
                'response': 'AI service is currently unavailable. Please ensure your API keys are properly configured in the .env file.'
            }), 503
        
        # Get memory context if enabled
        enhanced_prompt = message
        memory_context_used = False
        
        if use_memory:
            try:
                memory_service = current_app.config.get('MEMORY_SERVICE')
                if memory_service:
                    context = memory_service.get_enhanced_context(message, persona_id)
                    if context:
                        enhanced_prompt = f"{context}\n\nUser: {message}"
                        memory_context_used = True
            except Exception as e:
                logger.warning(f"Memory context failed: {e}")
        
        # Generate AI response
        try:
            ai_response = ai_service.generate_response(
                enhanced_prompt,
                model=data.get('model'),
                max_tokens=max_tokens,
                temperature=temperature,
                persona_id=persona_id
            )
            
            if not ai_response.get('success'):
                return jsonify({
                    'error': 'AI generation failed',
                    'message': ai_response.get('error', 'Unknown error'),
                    'response': 'I encountered an error while generating a response. Please try again.'
                }), 500
            
            response_text = ai_response.get('response', 'No response generated')
            model_used = ai_response.get('model', 'unknown')
            service_used = ai_response.get('service', 'unknown')
            
        except Exception as e:
            logger.error(f"AI response generation failed: {e}")
            return jsonify({
                'error': 'AI response failed',
                'message': str(e),
                'response': 'I encountered an error while processing your request. Please try again later.'
            }), 500
        
        # Store conversation in memory
        memory_stored = False
        if use_memory:
            try:
                memory_service = current_app.config.get('MEMORY_SERVICE')
                if memory_service:
                    memory_stored = memory_service.add_conversation_turn(
                        user_message=message,
                        ai_response=response_text,
                        user_id=user_id,
                        metadata={
                            'persona_id': persona_id,
                            'model_used': model_used,
                            'service_used': service_used,
                            'timestamp': datetime.now().isoformat()
                        }
                    )
            except Exception as e:
                logger.warning(f"Memory storage failed: {e}")
        
        # Return response
        return jsonify({
            'response': response_text,
            'message': response_text,  # For backward compatibility
            'model_used': model_used,
            'service_used': service_used,
            'persona_id': persona_id,
            'agent': service_used,  # For backward compatibility
            'enhanced_context_used': memory_context_used,
            'memory_stored': memory_stored,
            'conversation_id': f"conv_{int(datetime.now().timestamp())}_{user_id}",
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Chat endpoint failed: {e}")
        return jsonify({
            'error': 'Chat processing failed',
            'message': str(e),
            'response': 'An unexpected error occurred. Please try again.'
        }), 500

@chat_bp.route('/chat/history', methods=['GET'])
def chat_history():
    """Get conversation history"""
    try:
        user_id = request.args.get('user_id', 'default')
        limit = min(int(request.args.get('limit', 20)), 100)  # Max 100
        hours = int(request.args.get('hours', 24))
        persona_id = request.args.get('persona_id')
        
        memory_service = current_app.config.get('MEMORY_SERVICE')
        if not memory_service:
            return jsonify({
                'error': 'Memory service not available',
                'history': [],
                'count': 0
            }), 503
        
        # Get conversation history
        history = memory_service.get_conversation_history(user_id, limit)
        
        # Filter by persona if specified
        if persona_id:
            history = [
                h for h in history 
                if h.get('metadata', {}).get('persona_id') == persona_id
            ]
        
        # Filter by time range
        if hours < 8760:  # Less than a year
            try:
                from datetime import datetime, timedelta
                cutoff_time = datetime.now() - timedelta(hours=hours)
                history = [
                    h for h in history
                    if datetime.fromisoformat(h.get('timestamp', '1900-01-01')) > cutoff_time
                ]
            except Exception as e:
                logger.warning(f"Time filtering failed: {e}")
        
        # Convert to expected format
        formatted_history = []
        for item in history:
            formatted_history.extend([
                {
                    'content': item.get('user_message', ''),
                    'type': 'user_input',
                    'timestamp': item.get('timestamp', ''),
                    'persona_id': item.get('metadata', {}).get('persona_id', persona_id)
                },
                {
                    'content': item.get('ai_response', ''),
                    'type': 'ai_response', 
                    'timestamp': item.get('timestamp', ''),
                    'persona_id': item.get('metadata', {}).get('persona_id', persona_id)
                }
            ])
        
        return jsonify({
            'history': formatted_history,
            'count': len(formatted_history),
            'user_id': user_id
        })
        
    except Exception as e:
        logger.error(f"Chat history failed: {e}")
        return jsonify({
            'error': 'History retrieval failed',
            'message': str(e),
            'history': [],
            'count': 0
        }), 500

if __name__ == "__main__":
    print("Chat routes module loaded")
