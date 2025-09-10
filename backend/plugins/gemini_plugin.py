#!/usr/bin/env python3
"""
Google Gemini AI Plugin for CAT CHAT
Uses Google AI Studio API (free tier)
"""

import os
import logging
import requests
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class GeminiPlugin:
    """Google Gemini AI integration"""
    
    def __init__(self):
        self.name = "gemini"
        self.api_key = os.getenv('GOOGLE_AI_API_KEY') or os.getenv('GEMINI_API_KEY')
        self.enabled = bool(self.api_key)
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"
        
        if self.enabled:
            logger.info("✅ Gemini plugin initialized with API key")
        else:
            logger.warning("⚠️ Gemini plugin disabled - no GOOGLE_AI_API_KEY found")
    
    def generate_response(self, prompt: str, model: str = "gemini-1.5-pro", **kwargs) -> Dict[str, Any]:
        """Generate response using Gemini API with multimodal support"""
        if not self.enabled:
            raise Exception("Gemini API key not configured")
        
        try:
            url = f"{self.base_url}/models/{model}:generateContent"
            
            # Handle multimodal inputs
            files = kwargs.get('files', [])
            images = kwargs.get('images', [])
            
            contents = []
            parts = [{"text": prompt}]
            
            # Add image support
            for image in images:
                if isinstance(image, str):  # Base64 image
                    parts.append({
                        "inline_data": {
                            "mime_type": "image/jpeg",  # Default, should be detected
                            "data": image
                        }
                    })
                elif isinstance(image, dict) and 'data' in image:
                    parts.append({
                        "inline_data": {
                            "mime_type": image.get('mime_type', 'image/jpeg'),
                            "data": image['data']
                        }
                    })
            
            contents.append({"parts": parts})
            
            payload = {
                "contents": contents,
                "generationConfig": {
                    "temperature": kwargs.get('temperature', 0.7),
                    "topK": kwargs.get('topK', 40),
                    "topP": kwargs.get('topP', 0.95),
                    "maxOutputTokens": kwargs.get('max_tokens', 2048),
                },
                "safetySettings": [
                    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
                    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
                    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
                    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"}
                ]
            }
            
            response = requests.post(
                url,
                params={'key': self.api_key},
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if 'candidates' in data and len(data['candidates']) > 0:
                    candidate = data['candidates'][0]
                    if 'content' in candidate and 'parts' in candidate['content']:
                        text_response = candidate['content']['parts'][0]['text']
                        
                        return {
                            'response': text_response,
                            'model': model,
                            'service': 'gemini',
                            'status': 'success',
                            'usage': data.get('usageMetadata', {}),
                            'multimodal': len(images) > 0 or len(files) > 0,
                            'safety_ratings': candidate.get('safetyRatings', [])
                        }
                
                # If we get here, the response structure was unexpected
                logger.error(f"Unexpected Gemini response structure: {data}")
                raise Exception("Unexpected response format from Gemini")
                
            else:
                logger.error(f"Gemini API error: {response.status_code} - {response.text}")
                raise Exception(f"Gemini API error: {response.status_code}")
                
        except requests.exceptions.Timeout:
            raise Exception("Gemini API timeout")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Gemini API request failed: {e}")
        except Exception as e:
            logger.error(f"Gemini generation failed: {e}")
            raise e
    
    def get_available_models(self) -> list:
        """Get available Gemini models with their capabilities"""
        return [
            {
                "name": "gemini-1.5-pro",
                "description": "Most capable model with 2M token context",
                "capabilities": ["text", "images", "video", "audio", "code", "reasoning"]
            },
            {
                "name": "gemini-1.5-flash", 
                "description": "Fastest model with good quality",
                "capabilities": ["text", "images", "code", "speed"]
            },
            {
                "name": "gemini-pro-vision",
                "description": "Specialized for image understanding", 
                "capabilities": ["text", "images", "vision", "analysis"]
            }
        ]
    
    def get_status(self) -> Dict[str, Any]:
        """Get plugin status"""
        return {
            "name": self.name,
            "enabled": self.enabled,
            "api_key_configured": bool(self.api_key),
            "available_models": self.get_available_models() if self.enabled else []
        }

# Plugin metadata
__version__ = "1.0.0"
__description__ = "Google Gemini AI integration"
__author__ = "CAT CHAT Team"

# Create plugin instance
gemini_plugin = GeminiPlugin()
