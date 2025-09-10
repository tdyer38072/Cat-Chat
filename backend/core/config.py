#!/usr/bin/env python3
"""
Production Configuration Management
Centralized configuration with environment variable support and validation
"""

import os
import logging
from typing import Dict, Any, Optional
from pathlib import Path

# Load environment variables from .env file if available
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ Environment variables loaded from .env")
except ImportError:
    print("⚠️  python-dotenv not available, using system environment")

class Config:
    """Production-ready configuration management"""
    
    def __init__(self):
        # Server configuration
        self.HOST = os.getenv('HOST', '127.0.0.1')
        self.PORT = int(os.getenv('PORT', 5000))
        self.DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
        self.SECRET_KEY = os.getenv('SECRET_KEY', 'cat-chat-secret-key-2025')
        
        # API Keys - Critical for functionality
        self.OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
        self.CLAUDE_API_KEY = os.getenv('CLAUDE_API_KEY')
        
        # API Configuration
        self.OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
        self.CLAUDE_MODEL = os.getenv('CLAUDE_MODEL', 'claude-3-sonnet-20240229')
        self.MAX_TOKENS = int(os.getenv('MAX_TOKENS', 1000))
        self.TEMPERATURE = float(os.getenv('TEMPERATURE', 0.7))
        
        # Service timeouts and limits
        self.API_TIMEOUT = int(os.getenv('API_TIMEOUT', 30))
        self.MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 50 * 1024 * 1024))
        self.RATE_LIMIT_PER_MINUTE = int(os.getenv('RATE_LIMIT_PER_MINUTE', 60))
        
        # Circuit breaker settings
        self.CIRCUIT_BREAKER_FAILURE_THRESHOLD = int(os.getenv('CIRCUIT_BREAKER_FAILURE_THRESHOLD', 5))
        self.CIRCUIT_BREAKER_RECOVERY_TIMEOUT = int(os.getenv('CIRCUIT_BREAKER_RECOVERY_TIMEOUT', 60))
        
        # Logging configuration
        self.LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
        self.LOG_FORMAT = os.getenv('LOG_FORMAT', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        # Health check configuration
        self.HEALTH_CHECK_INTERVAL = int(os.getenv('HEALTH_CHECK_INTERVAL', 30))
        
        # Memory service configuration
        self.MEMORY_ENABLED = os.getenv('MEMORY_ENABLED', 'true').lower() == 'true'
        self.MEMORY_MAX_ENTRIES = int(os.getenv('MEMORY_MAX_ENTRIES', 10000))
        
        # Brain service configuration
        self.BRAIN_ENABLED = os.getenv('BRAIN_ENABLED', 'true').lower() == 'true'
        self.BRAIN_TRAINING_ENABLED = os.getenv('BRAIN_TRAINING_ENABLED', 'true').lower() == 'true'
        
        # Validate configuration
        self._validate_config()
    
    def _validate_config(self):
        """Validate critical configuration values"""
        errors = []
        
        # Check if at least one AI service is configured
        if not self.OPENAI_API_KEY and not self.CLAUDE_API_KEY:
            errors.append("❌ No AI API keys configured. Set OPENAI_API_KEY or CLAUDE_API_KEY")
        
        # Validate numeric ranges
        if self.PORT < 1 or self.PORT > 65535:
            errors.append(f"❌ Invalid PORT: {self.PORT}. Must be 1-65535")
        
        if self.MAX_TOKENS < 1 or self.MAX_TOKENS > 32000:
            errors.append(f"❌ Invalid MAX_TOKENS: {self.MAX_TOKENS}. Must be 1-32000")
        
        if self.TEMPERATURE < 0 or self.TEMPERATURE > 2:
            errors.append(f"❌ Invalid TEMPERATURE: {self.TEMPERATURE}. Must be 0-2")
        
        if errors:
            print("\\n".join(errors))
            raise ValueError("Configuration validation failed")
        
        print("✅ Configuration validation passed")
    
    def get_ai_service_status(self) -> Dict[str, bool]:
        """Get status of available AI services"""
        return {
            'openai': bool(self.OPENAI_API_KEY),
            'claude': bool(self.CLAUDE_API_KEY)
        }
    
    def get_user_tier(self) -> str:
        """Determine user tier based on available API keys"""
        ai_status = self.get_ai_service_status()
        
        if ai_status['openai'] and ai_status['claude']:
            return 'pro'  # Both services available
        elif ai_status['openai'] or ai_status['claude']:
            return 'lite'  # One service available
        else:
            return 'free'  # No services (shouldn't happen due to validation)
    
    def get_primary_ai_service(self) -> str:
        """Get the primary AI service to use"""
        if self.OPENAI_API_KEY:
            return 'openai'
        elif self.CLAUDE_API_KEY:
            return 'claude'
        else:
            raise ValueError("No AI services available")
    
    def get_fallback_ai_service(self) -> Optional[str]:
        """Get fallback AI service if primary fails"""
        primary = self.get_primary_ai_service()
        
        if primary == 'openai' and self.CLAUDE_API_KEY:
            return 'claude'
        elif primary == 'claude' and self.OPENAI_API_KEY:
            return 'openai'
        else:
            return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Export configuration as dictionary (excluding sensitive data)"""
        return {
            'server': {
                'host': self.HOST,
                'port': self.PORT,
                'debug': self.DEBUG
            },
            'ai_services': self.get_ai_service_status(),
            'user_tier': self.get_user_tier(),
            'primary_service': self.get_primary_ai_service(),
            'fallback_service': self.get_fallback_ai_service(),
            'features': {
                'memory_enabled': self.MEMORY_ENABLED,
                'brain_enabled': self.BRAIN_ENABLED,
                'brain_training_enabled': self.BRAIN_TRAINING_ENABLED
            },
            'limits': {
                'max_tokens': self.MAX_TOKENS,
                'temperature': self.TEMPERATURE,
                'api_timeout': self.API_TIMEOUT,
                'rate_limit_per_minute': self.RATE_LIMIT_PER_MINUTE
            }
        }

# Global configuration instance
config = Config()

def get_config() -> Config:
    """Get the global configuration instance"""
    return config

def setup_logging():
    """Setup production logging configuration"""
    logging.basicConfig(
        level=getattr(logging, config.LOG_LEVEL.upper()),
        format=config.LOG_FORMAT,
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('logs/catchat.log') if Path('logs').exists() else logging.StreamHandler()
        ]
    )
    
    # Create logs directory if it doesn't exist
    Path('logs').mkdir(exist_ok=True)
    
    return logging.getLogger(__name__)

def validate_environment():
    """Validate the runtime environment"""
    logger = logging.getLogger(__name__)
    
    # Check Python version
    import sys
    if sys.version_info < (3, 8):
        logger.error(f"❌ Python 3.8+ required, found {sys.version}")
        return False
    
    # Check required packages
    required_packages = ['flask', 'flask_cors', 'requests']
    if config.OPENAI_API_KEY:
        required_packages.append('openai')
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        logger.error(f"❌ Missing packages: {', '.join(missing_packages)}")
        logger.info(f"Install with: pip install {' '.join(missing_packages)}")
        return False
    
    logger.info("✅ Environment validation passed")
    return True

if __name__ == "__main__":
    # Test configuration
    print("🔧 CAT CHAT Configuration Test")
    print("=" * 40)
    
    try:
        config_dict = config.to_dict()
        import json
        print(json.dumps(config_dict, indent=2))
        print("\\n✅ Configuration loaded successfully")
    except Exception as e:
        print(f"❌ Configuration error: {e}")
