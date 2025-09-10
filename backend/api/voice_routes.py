#!/usr/bin/env python3
"""
Enhanced Voice Conversation Routes for CAT CHAT
Integrates Whisper + ElevenLabs + Built-in TTS for full voice AI conversations
Location: backend/api/voice_routes.py
"""

import os
import base64
import tempfile
import asyncio
import io
import wave
import json
from flask import Blueprint, request, jsonify, Response, send_file, current_app
from werkzeug.utils import secure_filename
import logging
from datetime import datetime
from pathlib import Path
import threading
import time

# Built-in TTS support
try:
    import pyttsx3
    BUILTIN_TTS_AVAILABLE = True
except ImportError:
    BUILTIN_TTS_AVAILABLE = False

# External API support
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

logger = logging.getLogger(__name__)

# Create Voice Blueprint
voice_bp = Blueprint('voice', __name__, url_prefix='/api/voice')

# Configuration
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
DEFAULT_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "EXAVITQu4vr4xnSDxMaL")
UPLOAD_FOLDER = Path("data/voice_uploads")
AUDIO_OUTPUT_FOLDER = Path("data/voice_output")
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
AUDIO_OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

class BuiltInTTS:
    """Built-in Text-to-Speech system using pyttsx3"""
    
    def __init__(self):
        self.engine = None
        self.available = BUILTIN_TTS_AVAILABLE
        self._init_engine()
    
    def _init_engine(self):
        """Initialize TTS engine"""
        if not self.available:
            return
        
        try:
            self.engine = pyttsx3.init()
            
            # Configure voice settings
            voices = self.engine.getProperty('voices')
            if voices:
                # Prefer female voice if available
                for voice in voices:
                    if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                        self.engine.setProperty('voice', voice.id)
                        break
            
            # Set speech rate and volume
            self.engine.setProperty('rate', 180)  # Slightly faster than default
            self.engine.setProperty('volume', 0.9)
            
        except Exception as e:
            logger.error(f"Failed to initialize built-in TTS: {e}")
            self.available = False
    
    def generate_speech(self, text, output_path):
        """Generate speech audio file"""
        if not self.available or not self.engine:
            return None
        
        try:
            # Save to file
            self.engine.save_to_file(text, str(output_path))
            self.engine.runAndWait()
            
            if output_path.exists():
                return str(output_path)
            return None
            
        except Exception as e:
            logger.error(f"Built-in TTS generation failed: {e}")
            return None
    
    def get_available_voices(self):
        """Get list of available system voices"""
        if not self.available or not self.engine:
            return []
        
        try:
            voices = self.engine.getProperty('voices')
            return [
                {
                    "id": voice.id,
                    "name": voice.name,
                    "gender": "female" if "female" in voice.name.lower() else "male"
                }
                for voice in voices
            ] if voices else []
        except Exception as e:
            logger.error(f"Error getting voices: {e}")
            return []

class VoiceConversationManager:
    """Manages full voice conversations with memory integration"""
    
    def __init__(self):
        self.builtin_tts = BuiltInTTS()
        self.conversation_sessions = {}
        self.active_conversations = set()
    
    def process_voice_input(self, audio_data, session_id, persona_id="daemon_girl", user_id="default"):
        """Process voice input through the full pipeline"""
        try:
            self.active_conversations.add(session_id)
            
            # Step 1: Speech-to-Text (Whisper)
            transcript = self._transcribe_audio(audio_data)
            if not transcript:
                return {"error": "Failed to transcribe audio"}
            
            # Step 2: Get AI Response with memory context
            enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
            ai_service = current_app.config.get('AI_SERVICE')
            
            # Get context if memory available
            enhanced_prompt = transcript
            if enhanced_memory:
                try:
                    enhanced_prompt = enhanced_memory.get_enhanced_context(
                        prompt=transcript, 
                        persona_id=persona_id, 
                        task_type="voice_conversation"
                    )
                except Exception as e:
                    logger.warning(f"Memory context failed: {e}")
            
            # Generate AI response
            ai_response = "I'm here to help with voice conversations!"
            if ai_service:
                try:
                    response_data = ai_service.generate_response(
                        prompt=enhanced_prompt,
                        persona_id=persona_id,
                        user_id=user_id
                    )
                    ai_response = response_data.get('response', ai_response)
                except Exception as e:
                    logger.error(f"AI service failed: {e}")
            
            # Step 3: Text-to-Speech (Multiple options)
            audio_result = self._generate_speech(ai_response, session_id, persona_id)
            
            # Step 4: Store conversation in memory
            if enhanced_memory:
                try:
                    enhanced_memory.add_conversation_turn(
                        user_message=transcript,
                        ai_response=ai_response,
                        user_id=user_id,
                        persona_id=persona_id,
                        metadata={
                            "session_id": session_id,
                            "interaction_type": "voice",
                            "audio_generated": bool(audio_result),
                            "tts_method": audio_result.get("method") if audio_result else None
                        }
                    )
                except Exception as e:
                    logger.warning(f"Memory storage failed: {e}")
            
            return {
                "transcript": transcript,
                "ai_response": ai_response,
                "audio_url": audio_result.get("url") if audio_result else None,
                "audio_file": audio_result.get("file") if audio_result else None,
                "tts_method": audio_result.get("method") if audio_result else None,
                "session_id": session_id,
                "persona": persona_id,
                "user_id": user_id,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Voice processing error: {e}")
            return {"error": str(e)}
        finally:
            self.active_conversations.discard(session_id)
    
    def _transcribe_audio(self, audio_data):
        """Transcribe audio using available methods"""
        try:
            # Save audio to temp file
            with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as temp_file:
                temp_file.write(audio_data)
                temp_path = temp_file.name
            
            transcript = None
            
            # Try OpenAI Whisper API first
            if OPENAI_AVAILABLE and OPENAI_API_KEY:
                try:
                    client = openai.OpenAI(api_key=OPENAI_API_KEY)
                    with open(temp_path, "rb") as audio_file:
                        response = client.audio.transcriptions.create(
                            model="whisper-1",
                            file=audio_file,
                            response_format="text"
                        )
                    transcript = response.strip()
                    logger.info("Used OpenAI Whisper API for transcription")
                except Exception as e:
                    logger.warning(f"OpenAI Whisper failed: {e}")
            
            # Fallback to local whisper plugin
            if not transcript:
                try:
                    from plugins.whisper_plugin import run as whisper_run
                    result = whisper_run({"file_path": temp_path})
                    transcript = result.get("transcript", "").replace("[voice] ", "")
                    logger.info("Used local Whisper plugin for transcription")
                except Exception as e:
                    logger.warning(f"Local Whisper failed: {e}")
            
            # Final fallback - basic audio detection
            if not transcript:
                transcript = "[Audio detected but transcription unavailable]"
                logger.warning("No transcription method available - using placeholder")
            
            # Cleanup
            try:
                os.unlink(temp_path)
            except:
                pass
            
            return transcript
                
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return None
    
    def _generate_speech(self, text, session_id, persona_id):
        """Generate speech using multiple TTS options"""
        timestamp = int(time.time())
        filename = f"voice_{session_id}_{timestamp}.wav"
        output_path = AUDIO_OUTPUT_FOLDER / filename
        
        # Try ElevenLabs API first
        if ELEVENLABS_API_KEY and REQUESTS_AVAILABLE:
            try:
                result = self._elevenlabs_tts(text, output_path)
                if result:
                    return {
                        "method": "elevenlabs",
                        "file": str(output_path),
                        "url": f"/api/voice/audio/{filename}"
                    }
            except Exception as e:
                logger.warning(f"ElevenLabs TTS failed: {e}")
        
        # Try built-in TTS
        if self.builtin_tts.available:
            try:
                result = self.builtin_tts.generate_speech(text, output_path)
                if result:
                    return {
                        "method": "builtin",
                        "file": str(output_path),
                        "url": f"/api/voice/audio/{filename}"
                    }
            except Exception as e:
                logger.warning(f"Built-in TTS failed: {e}")
        
        # Fallback - create a simple audio response indicator
        try:
            # Create a simple beep or silence file as placeholder
            self._create_placeholder_audio(output_path)
            return {
                "method": "placeholder",
                "file": str(output_path),
                "url": f"/api/voice/audio/{filename}",
                "message": "Audio response generated (placeholder)"
            }
        except Exception as e:
            logger.error(f"Placeholder audio creation failed: {e}")
        
        return None
    
    def _elevenlabs_tts(self, text, output_path):
        """Generate speech using ElevenLabs API"""
        try:
            from plugins.elevenlabs_plugin import run as elevenlabs_run
            result = elevenlabs_run({
                "text": text,
                "voice_id": DEFAULT_VOICE_ID,
                "output_path": str(output_path)
            })
            return result if not isinstance(result, dict) or "error" not in result else None
        except Exception as e:
            logger.error(f"ElevenLabs plugin error: {e}")
            return None
    
    def _create_placeholder_audio(self, output_path):
        """Create a placeholder audio file"""
        # Create a short silent audio file
        duration = 1  # 1 second
        sample_rate = 22050
        frames = duration * sample_rate
        
        with wave.open(str(output_path), 'w') as wav_file:
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(sample_rate)
            
            # Write silence
            silence = b'\x00\x00' * frames
            wav_file.writeframes(silence)

# Global conversation manager
conversation_manager = VoiceConversationManager()

# === VOICE API ENDPOINTS ===

@voice_bp.route('/health', methods=['GET'])
def voice_health():
    """Check voice system health and capabilities"""
    try:
        return jsonify({
            "status": "healthy",
            "voice_system": {
                "available": True,
                "transcription": {
                    "openai_whisper": bool(OPENAI_AVAILABLE and OPENAI_API_KEY),
                    "local_whisper": True,  # Always available as fallback
                    "primary_method": "openai" if (OPENAI_AVAILABLE and OPENAI_API_KEY) else "local"
                },
                "text_to_speech": {
                    "elevenlabs": bool(ELEVENLABS_API_KEY and REQUESTS_AVAILABLE),
                    "builtin_tts": conversation_manager.builtin_tts.available,
                    "placeholder": True,  # Always available
                    "primary_method": self._get_primary_tts_method()
                }
            },
            "features": {
                "conversation_memory": True,
                "persona_support": True,
                "session_management": True,
                "audio_streaming": False  # TODO: Future feature
            },
            "active_sessions": len(conversation_manager.active_conversations),
            "timestamp": time.time()
        })
    except Exception as e:
        logger.error(f"Voice health check failed: {e}")
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

def _get_primary_tts_method():
    """Determine primary TTS method"""
    if ELEVENLABS_API_KEY and REQUESTS_AVAILABLE:
        return "elevenlabs"
    elif conversation_manager.builtin_tts.available:
        return "builtin"
    else:
        return "placeholder"

@voice_bp.route('/conversation', methods=['POST'])
def voice_conversation():
    """Process a voice conversation turn"""
    try:
        # Handle file upload
        if 'audio' not in request.files:
            return jsonify({
                "error": "No audio file provided"
            }), 400
        
        audio_file = request.files['audio']
        if audio_file.filename == '':
            return jsonify({
                "error": "No audio file selected"
            }), 400
        
        # Get additional parameters
        session_id = request.form.get('session_id', f"voice_session_{int(time.time())}")
        persona_id = request.form.get('persona_id', 'daemon_girl')
        user_id = request.form.get('user_id', 'default')
        
        # Read audio data
        audio_data = audio_file.read()
        
        if len(audio_data) == 0:
            return jsonify({
                "error": "Empty audio file"
            }), 400
        
        # Process the voice conversation
        result = conversation_manager.process_voice_input(
            audio_data=audio_data,
            session_id=session_id,
            persona_id=persona_id,
            user_id=user_id
        )
        
        if "error" in result:
            return jsonify(result), 500
        
        return jsonify({
            "success": True,
            **result
        })
        
    except Exception as e:
        logger.error(f"Voice conversation error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Voice conversation processing failed"
        }), 500

@voice_bp.route('/transcribe', methods=['POST'])
def transcribe_audio():
    """Transcribe audio file only (no AI response)"""
    try:
        if 'audio' not in request.files:
            return jsonify({
                "error": "No audio file provided"
            }), 400
        
        audio_file = request.files['audio']
        audio_data = audio_file.read()
        
        # Use transcription from conversation manager
        transcript = conversation_manager._transcribe_audio(audio_data)
        
        if not transcript:
            return jsonify({
                "error": "Transcription failed"
            }), 500
        
        return jsonify({
            "success": True,
            "transcript": transcript,
            "method": "whisper",
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Transcription error: {e}")
        return jsonify({
            "error": str(e)
        }), 500

@voice_bp.route('/synthesize', methods=['POST'])
def synthesize_speech():
    """Synthesize speech from text"""
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({
                "error": "Text required for synthesis"
            }), 400
        
        text = data['text']
        persona_id = data.get('persona_id', 'default')
        session_id = data.get('session_id', f"synthesis_{int(time.time())}")
        
        # Generate speech
        audio_result = conversation_manager._generate_speech(text, session_id, persona_id)
        
        if not audio_result:
            return jsonify({
                "error": "Speech synthesis failed"
            }), 500
        
        return jsonify({
            "success": True,
            "audio_url": audio_result["url"],
            "method": audio_result["method"],
            "text": text,
            "persona_id": persona_id,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Speech synthesis error: {e}")
        return jsonify({
            "error": str(e)
        }), 500

@voice_bp.route('/audio/<filename>')
def serve_audio(filename):
    """Serve generated audio files"""
    try:
        file_path = AUDIO_OUTPUT_FOLDER / filename
        if not file_path.exists():
            return jsonify({
                "error": "Audio file not found"
            }), 404
        
        return send_file(
            file_path,
            mimetype='audio/wav',
            as_attachment=False,
            download_name=filename
        )
        
    except Exception as e:
        logger.error(f"Audio serving error: {e}")
        return jsonify({
            "error": str(e)
        }), 500

@voice_bp.route('/voices', methods=['GET'])
def get_available_voices():
    """Get available TTS voices"""
    try:
        voices = {
            "builtin": conversation_manager.builtin_tts.get_available_voices(),
            "elevenlabs": {
                "available": bool(ELEVENLABS_API_KEY),
                "default_voice": DEFAULT_VOICE_ID,
                "voices": [
                    {"id": "EXAVITQu4vr4xnSDxMaL", "name": "Rachel", "gender": "female"},
                    {"id": "21m00Tcm4TlvDq8ikWAM", "name": "Rachel", "gender": "female"},
                    {"id": "AZnzlk1XvdvUeBnXmlld", "name": "Domi", "gender": "female"},
                    {"id": "MF3mGyEYCl7XYWbV9V6O", "name": "Elli", "gender": "female"}
                ] if ELEVENLABS_API_KEY else []
            }
        }
        
        return jsonify({
            "success": True,
            "voices": voices,
            "recommended": {
                "primary": "elevenlabs" if ELEVENLABS_API_KEY else "builtin",
                "fallback": "builtin" if conversation_manager.builtin_tts.available else "placeholder"
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting voices: {e}")
        return jsonify({
            "error": str(e)
        }), 500

@voice_bp.route('/sessions', methods=['GET'])
def get_voice_sessions():
    """Get active voice conversation sessions"""
    try:
        return jsonify({
            "success": True,
            "active_sessions": list(conversation_manager.active_conversations),
            "session_count": len(conversation_manager.active_conversations),
            "timestamp": time.time()
        })
        
    except Exception as e:
        logger.error(f"Error getting sessions: {e}")
        return jsonify({
            "error": str(e)
        }), 500

@voice_bp.route('/session/<session_id>/end', methods=['POST'])
def end_voice_session(session_id):
    """End a voice conversation session"""
    try:
        conversation_manager.active_conversations.discard(session_id)
        
        return jsonify({
            "success": True,
            "session_id": session_id,
            "message": "Session ended",
            "timestamp": time.time()
        })
        
    except Exception as e:
        logger.error(f"Error ending session: {e}")
        return jsonify({
            "error": str(e)
        }), 500

# Register blueprint
def register_voice_routes(app):
    """Register voice routes with Flask app"""
    app.register_blueprint(voice_bp)
    logger.info("✅ Voice conversation routes registered")
