#!/usr/bin/env python3
"""
MINIMAL WORKING AI SERVICE - EMERGENCY FIX
Just get the damn thing talking to Claude/OpenAI
"""

import os
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class SimpleAIService:
    """Minimal AI service that actually works"""
    
    def __init__(self):
        self.openai_available = bool(os.getenv('OPENAI_API_KEY'))
        self.claude_available = bool(os.getenv('CLAUDE_API_KEY'))
        self.gemini_available = bool(os.getenv('GOOGLE_AI_API_KEY') or os.getenv('GEMINI_API_KEY'))
        
        logger.info(f"🔑 OpenAI available: {self.openai_available}")
        logger.info(f"🔑 Claude available: {self.claude_available}")
        logger.info(f"🔑 Gemini available: {self.gemini_available}")
        
        if not (self.openai_available or self.claude_available or self.gemini_available):
            logger.error("❌ NO API KEYS FOUND!")
    
    def generate_response(self, prompt: str, persona_id: str = 'default', 
                         user_id: str = 'default', **kwargs) -> Dict[str, Any]:
        """Generate AI response - SIMPLE VERSION THAT WORKS"""
        
        try:
            # Try Claude first if available
            if self.claude_available:
                return self._call_claude_simple(prompt)
            
            # Try Gemini second if Claude fails
            elif self.gemini_available:
                return self._call_gemini_simple(prompt)
            
            # Try OpenAI if others fail
            elif self.openai_available:
                return self._call_openai_simple(prompt)
            
            # No services available
            else:
                return {
                    'response': "❌ No AI API keys configured. Please add OPENAI_API_KEY, CLAUDE_API_KEY, or GOOGLE_AI_API_KEY to your .env file.",
                    'model': 'no-api-keys',
                    'service': 'error',
                    'error': 'No API keys'
                }
                
        except Exception as e:
            logger.error(f"AI service error: {e}")
            return {
                'response': f"AI service error: {str(e)}. Check your API keys and try again.",
                'model': 'error',
                'service': 'error',
                'error': str(e)
            }
    
    def _call_claude_simple(self, prompt: str) -> Dict[str, Any]:
        """Call Claude API - SIMPLE VERSION"""
        try:
            import requests
            
            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": os.getenv('CLAUDE_API_KEY'),
                    "content-type": "application/json",
                    "anthropic-version": "2023-06-01"
                },
                json={
                    "model": "claude-3-sonnet-20240229",
                    "max_tokens": 1000,
                    "messages": [{"role": "user", "content": prompt}]
                },
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'response': data['content'][0]['text'],
                    'model': 'claude-3-sonnet-20240229',
                    'service': 'claude',
                    'status': 'success'
                }
            else:
                logger.error(f"Claude API error: {response.status_code} - {response.text}")
                raise Exception(f"Claude API error: {response.status_code}")
                
        except Exception as e:
            logger.error(f"Claude call failed: {e}")
            # Try Gemini as fallback
            if self.gemini_available:
                return self._call_gemini_simple(prompt)
            # Try OpenAI as last fallback
            elif self.openai_available:
                return self._call_openai_simple(prompt)
            else:
                raise e
    
    def _call_openai_simple(self, prompt: str) -> Dict[str, Any]:
        """Call OpenAI API - SIMPLE VERSION"""
        try:
            from openai import OpenAI
            
            client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
            
            response = client.chat.completions.create(
                model="gpt-4-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            return {
                'response': response.choices[0].message.content,
                'model': 'gpt-4-turbo',
                'service': 'openai',
                'status': 'success'
            }
            
        except Exception as e:
            logger.error(f"OpenAI call failed: {e}")
            raise e
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get service status"""
        return {
            'openai_available': self.openai_available,
            'claude_available': self.claude_available,
            'gemini_available': self.gemini_available,
            'status': 'ready' if (self.openai_available or self.claude_available or self.gemini_available) else 'no_keys'
        }
    
    def _call_gemini_simple(self, prompt: str) -> Dict[str, Any]:
        """Call Google Gemini API - SIMPLE VERSION"""
        try:
            import requests
            
            api_key = os.getenv('GOOGLE_AI_API_KEY') or os.getenv('GEMINI_API_KEY')
            if not api_key:
                raise Exception("No Gemini API key found")
            
            url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-pro:generateContent"
            
            payload = {
                "contents": [{
                    "parts": [{"text": prompt}]
                }],
                "generationConfig": {
                    "temperature": 0.7,
                    "topK": 40,
                    "topP": 0.95,
                    "maxOutputTokens": 1000,
                }
            }
            
            response = requests.post(
                url,
                params={'key': api_key},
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
                            'model': 'gemini-1.5-pro',
                            'service': 'gemini',
                            'status': 'success'
                        }
                
                raise Exception("Unexpected Gemini response format")
            else:
                logger.error(f"Gemini API error: {response.status_code} - {response.text}")
                raise Exception(f"Gemini API error: {response.status_code}")
                
        except Exception as e:
            logger.error(f"Gemini call failed: {e}")
            raise e

# Global instance
_simple_ai_service = None

def get_ai_service():
    """Get simple AI service"""
    global _simple_ai_service
    if _simple_ai_service is None:
        _simple_ai_service = SimpleAIService()
    return _simple_ai_service
