#!/usr/bin/env python3
"""
CAT CHAT v3.0 - AI Service (Production Safe)
Purpose: Unified AI service with multiple provider support and graceful fallbacks
"""

import os
import logging
import json
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class UnifiedAIService:
    """
    Production-safe AI service with multiple providers and fallbacks
    """
    
    def __init__(self):
        self.available = False
        self.openai_available = False
        self.claude_available = False
        self.primary_service = None
        self.fallback_service = None
        
        self._initialize_services()
    
    def _initialize_services(self):
        """Initialize AI services with graceful fallbacks"""
        try:
            # Check for OpenAI
            openai_key = os.getenv('OPENAI_API_KEY')
            if openai_key and openai_key.startswith('sk-'):
                try:
                    import openai
                    openai.api_key = openai_key
                    self.openai_available = True
                    self.primary_service = "openai"
                    logger.info("✅ OpenAI service available")
                except ImportError:
                    logger.warning("⚠️ OpenAI library not installed")
                except Exception as e:
                    logger.warning(f"⚠️ OpenAI initialization failed: {e}")
            
            # Check for Claude
            claude_key = os.getenv('CLAUDE_API_KEY')
            if claude_key and claude_key.startswith('sk-ant-'):
                try:
                    import anthropic
                    self.claude_available = True
                    if not self.primary_service:
                        self.primary_service = "claude"
                    else:
                        self.fallback_service = "claude"
                    logger.info("✅ Claude service available")
                except ImportError:
                    logger.warning("⚠️ Anthropic library not installed")
                except Exception as e:
                    logger.warning(f"⚠️ Claude initialization failed: {e}")
            
            # Set availability
            self.available = self.openai_available or self.claude_available
            
            if self.available:
                logger.info(f"✅ AI Service initialized - Primary: {self.primary_service}, Fallback: {self.fallback_service}")
            else:
                logger.warning("⚠️ No AI services available - will provide fallback responses")
                
        except Exception as e:
            logger.error(f"❌ AI Service initialization failed: {e}")
            self.available = False
    
    def generate_response(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """
        Generate AI response with fallback handling
        """
        try:
            if not self.available:
                return self._fallback_response(prompt)
            
            # Try primary service
            if self.primary_service == "openai" and self.openai_available:
                result = self._openai_request(prompt, **kwargs)
                if result.get('success'):
                    return result
            
            if self.primary_service == "claude" and self.claude_available:
                result = self._claude_request(prompt, **kwargs)
                if result.get('success'):
                    return result
            
            # Try fallback service
            if self.fallback_service == "openai" and self.openai_available:
                result = self._openai_request(prompt, **kwargs)
                if result.get('success'):
                    return result
            
            if self.fallback_service == "claude" and self.claude_available:
                result = self._claude_request(prompt, **kwargs)
                if result.get('success'):
                    return result
            
            # Final fallback
            return self._fallback_response(prompt)
            
        except Exception as e:
            logger.error(f"❌ AI response generation failed: {e}")
            return self._fallback_response(prompt, error=str(e))
    
    def _openai_request(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """Make OpenAI API request"""
        try:
            import openai
            
            response = openai.ChatCompletion.create(
                model=kwargs.get('model', 'gpt-3.5-turbo'),
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=kwargs.get('max_tokens', 1000),
                temperature=kwargs.get('temperature', 0.7)
            )
            
            return {
                'success': True,
                'response': response.choices[0].message.content,
                'model': response.model,
                'service': 'openai'
            }
            
        except Exception as e:
            logger.warning(f"⚠️ OpenAI request failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def _claude_request(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """Make Claude API request"""
        try:
            import anthropic
            
            client = anthropic.Anthropic(api_key=os.getenv('CLAUDE_API_KEY'))
            
            response = client.messages.create(
                model=kwargs.get('model', 'claude-3-sonnet-20240229'),
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=kwargs.get('max_tokens', 1000)
            )
            
            return {
                'success': True,
                'response': response.content[0].text,
                'model': response.model,
                'service': 'claude'
            }
            
        except Exception as e:
            logger.warning(f"⚠️ Claude request failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def _fallback_response(self, prompt: str, error: str = None) -> Dict[str, Any]:
        """Provide fallback response when AI services are unavailable"""
        fallback_text = (
            "I'm currently unable to connect to AI services. "
            "Please check your API keys in the .env file and ensure you have a stable internet connection. "
            f"Your message was: '{prompt[:100]}...'"
        )
        
        if error:
            fallback_text += f" (Error: {error})"
        
        return {
            'success': True,
            'response': fallback_text,
            'model': 'fallback',
            'service': 'fallback'
        }
    
    def get_status(self) -> Dict[str, Any]:
        """Get AI service status"""
        return {
            'available': self.available,
            'openai_available': self.openai_available,
            'claude_available': self.claude_available,
            'primary_service': self.primary_service,
            'fallback_service': self.fallback_service
        }

# Global service instance
_ai_service = None

def get_ai_service() -> UnifiedAIService:
    """Get the global AI service instance"""
    global _ai_service
    if _ai_service is None:
        _ai_service = UnifiedAIService()
    return _ai_service

# For backward compatibility
def create_ai_service():
    """Create AI service (legacy function)"""
    return get_ai_service()

if __name__ == "__main__":
    # Test the service
    service = get_ai_service()
    print(f"AI Service Status: {service.get_status()}")
