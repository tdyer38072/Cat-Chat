# === plugin_api.py ===
# 📁 Location: backend/plugins/
# 🔍 Purpose: API key management and BYOK functionality
# =====================================================

"""
CAT CHAT API Plugin
Handles API key management including:
- BYOK (Bring Your Own Key) login
- Key validation and status checking
- Tier determination based on available keys
"""

import os
import json
import logging
from typing import Dict, Any, Optional
from pathlib import Path
import openai
import requests

logger = logging.getLogger(__name__)

class APIPlugin:
    """API key management plugin"""
    
    def __init__(self):
        self.api_keys_file = Path('backend/plugins/api_keys.json')
        self.load_api_keys()
        logger.info("API Plugin initialized")
    
    def load_api_keys(self):
        """Load stored API keys"""
        self.stored_keys = {}
        if self.api_keys_file.exists():
            try:
                with open(self.api_keys_file, 'r') as f:
                    self.stored_keys = json.load(f)
            except Exception as e:
                logger.error(f"Failed to load API keys: {e}")
                self.stored_keys = {}
    
    def save_api_keys(self):
        """Save API keys to file"""
        try:
            self.api_keys_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.api_keys_file, 'w') as f:
                json.dump(self.stored_keys, f, indent=2)
            return True
        except Exception as e:
            logger.error(f"Failed to save API keys: {e}")
            return False
    
    def handle_login(self, payload: Dict) -> Dict:
        """Handle API key login"""
        try:
            provider = payload.get('provider', '').lower()
            api_key = payload.get('api_key', '')
            
            if not provider or not api_key:
                return {
                    "error": "Missing provider or api_key",
                    "message": "Please provide both 'provider' and 'api_key'"
                }
            
            # Validate the API key
            if provider == 'openai':
                valid = self._validate_openai_key(api_key)
            elif provider == 'claude' or provider == 'anthropic':
                valid = self._validate_claude_key(api_key)
            else:
                return {
                    "error": "Unknown provider",
                    "message": f"Provider '{provider}' not supported. Use 'openai' or 'claude'"
                }
            
            if not valid:
                return {
                    "error": "Invalid API key",
                    "message": f"The provided {provider} API key is invalid or inactive"
                }
            
            # Store the key (encrypted in production)
            user_id = payload.get('user_id', 'default')
            if user_id not in self.stored_keys:
                self.stored_keys[user_id] = {}
            
            self.stored_keys[user_id][provider] = {
                'key': api_key[:8] + '...' + api_key[-4:],  # Store masked version
                'full_key': api_key,  # In production, encrypt this
                'added_at': os.path.getmtime('.')
            }
            
            # Set environment variable for current session
            if provider == 'openai':
                os.environ['OPENAI_API_KEY'] = api_key
                openai.api_key = api_key
            else:
                os.environ['CLAUDE_API_KEY'] = api_key
            
            self.save_api_keys()
            
            # Determine new tier
            tier = self._determine_tier(user_id)
            
            return {
                "status": "success",
                "message": f"Successfully added {provider} API key",
                "provider": provider,
                "tier": tier,
                "capabilities": self._get_tier_capabilities(tier)
            }
            
        except Exception as e:
            logger.error(f"Login error: {e}")
            return {"error": str(e)}
    
    def handle_status(self, payload: Dict) -> Dict:
        """Get API key status"""
        try:
            user_id = payload.get('user_id', 'default')
            
            # Check environment keys
            env_keys = {
                'openai': bool(os.getenv('OPENAI_API_KEY')),
                'claude': bool(os.getenv('CLAUDE_API_KEY'))
            }
            
            # Check stored keys
            stored = self.stored_keys.get(user_id, {})
            stored_keys = {
                'openai': 'openai' in stored,
                'claude': 'claude' in stored or 'anthropic' in stored
            }
            
            # Combine status
            active_keys = {
                'openai': env_keys['openai'] or stored_keys['openai'],
                'claude': env_keys['claude'] or stored_keys['claude']
            }
            
            # Determine tier
            tier = self._determine_tier(user_id)
            
            return {
                "status": "success",
                "active_keys": active_keys,
                "tier": tier,
                "capabilities": self._get_tier_capabilities(tier),
                "providers": {
                    "openai": {
                        "active": active_keys['openai'],
                        "models": ["gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"] if active_keys['openai'] else []
                    },
                    "claude": {
                        "active": active_keys['claude'],
                        "models": ["claude-3-opus", "claude-3-sonnet"] if active_keys['claude'] else []
                    }
                }
            }
            
        except Exception as e:
            logger.error(f"Status check error: {e}")
            return {"error": str(e)}
    
    def handle_logout(self, payload: Dict) -> Dict:
        """Remove API key"""
        try:
            provider = payload.get('provider', '').lower()
            user_id = payload.get('user_id', 'default')
            
            if not provider:
                return {"error": "No provider specified"}
            
            # Remove from stored keys
            if user_id in self.stored_keys:
                if provider in self.stored_keys[user_id]:
                    del self.stored_keys[user_id][provider]
                    self.save_api_keys()
            
            # Clear from environment
            if provider == 'openai':
                if 'OPENAI_API_KEY' in os.environ:
                    del os.environ['OPENAI_API_KEY']
            else:
                if 'CLAUDE_API_KEY' in os.environ:
                    del os.environ['CLAUDE_API_KEY']
            
            # Determine new tier
            tier = self._determine_tier(user_id)
            
            return {
                "status": "success",
                "message": f"Removed {provider} API key",
                "tier": tier
            }
            
        except Exception as e:
            logger.error(f"Logout error: {e}")
            return {"error": str(e)}
    
    def handle_validate(self, payload: Dict) -> Dict:
        """Validate an API key without storing it"""
        try:
            provider = payload.get('provider', '').lower()
            api_key = payload.get('api_key', '')
            
            if not provider or not api_key:
                return {"error": "Missing provider or api_key"}
            
            if provider == 'openai':
                valid = self._validate_openai_key(api_key)
            elif provider == 'claude' or provider == 'anthropic':
                valid = self._validate_claude_key(api_key)
            else:
                return {"error": f"Unknown provider: {provider}"}
            
            return {
                "status": "success",
                "valid": valid,
                "provider": provider
            }
            
        except Exception as e:
            logger.error(f"Validation error: {e}")
            return {"error": str(e)}
    
    def _validate_openai_key(self, api_key: str) -> bool:
        """Validate OpenAI API key"""
        try:
            # Store current key
            current_key = openai.api_key
            
            # Test with provided key
            openai.api_key = api_key
            
            # Make a minimal API call
            response = openai.Model.list()
            
            # Restore original key
            openai.api_key = current_key
            
            return True
            
        except Exception as e:
            logger.error(f"OpenAI key validation failed: {e}")
            # Restore original key
            if 'current_key' in locals():
                openai.api_key = current_key
            return False
    
    def _validate_claude_key(self, api_key: str) -> bool:
        """Validate Claude API key"""
        try:
            # Test with a minimal request
            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": api_key,
                    "content-type": "application/json",
                    "anthropic-version": "2023-06-01"
                },
                json={
                    "model": "claude-3-sonnet-20240229",
                    "max_tokens": 1,
                    "messages": [{"role": "user", "content": "test"}]
                }
            )
            
            # Check if request succeeded or got auth error
            if response.status_code == 200:
                return True
            elif response.status_code == 401:
                return False
            else:
                # Other errors might be rate limits, etc
                return True
                
        except Exception as e:
            logger.error(f"Claude key validation failed: {e}")
            return False
    
    def _determine_tier(self, user_id: str) -> str:
        """Determine user tier based on available keys"""
        # Check environment keys
        has_openai = bool(os.getenv('OPENAI_API_KEY'))
        has_claude = bool(os.getenv('CLAUDE_API_KEY'))
        
        # Check stored keys
        if user_id in self.stored_keys:
            stored = self.stored_keys[user_id]
            has_openai = has_openai or 'openai' in stored
            has_claude = has_claude or 'claude' in stored or 'anthropic' in stored
        
        # Determine tier
        if has_openai and has_claude:
            return 'pro'
        elif has_openai or has_claude:
            return 'lite'
        else:
            return 'free'
    
    def _get_tier_capabilities(self, tier: str) -> Dict:
        """Get capabilities for a tier"""
        capabilities = {
            'free': {
                'models': [],
                'max_requests_per_day': 10,
                'features': ['basic_chat'],
                'memory_scope': 'session'
            },
            'lite': {
                'models': ['gpt-3.5-turbo'] if os.getenv('OPENAI_API_KEY') else ['claude-3-sonnet'],
                'max_requests_per_day': 100,
                'features': ['chat', 'code', 'memory'],
                'memory_scope': 'day'
            },
            'pro': {
                'models': ['gpt-4o', 'gpt-4-turbo', 'claude-3-opus', 'claude-3-sonnet'],
                'max_requests_per_day': 1000,
                'features': ['chat', 'code', 'memory', 'personas', 'tools', 'longform'],
                'memory_scope': 'unlimited'
            }
        }
        
        return capabilities.get(tier, capabilities['free'])

def handle_api_request(payload: Dict) -> Dict:
    """Main handler for API plugin requests"""
    plugin = APIPlugin()
    
    action = payload.get('action', 'status')
    
    if action == 'login':
        return plugin.handle_login(payload)
    elif action == 'logout':
        return plugin.handle_logout(payload)
    elif action == 'status':
        return plugin.handle_status(payload)
    elif action == 'validate':
        return plugin.handle_validate(payload)
    else:
        return {"error": f"Unknown action: {action}"}

# Plugin metadata
__version__ = "1.0.0"
__description__ = "API key management and BYOK functionality"
__author__ = "CAT CHAT Team"
