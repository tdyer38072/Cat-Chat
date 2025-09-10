#!/usr/bin/env python3
"""
CAT CHAT Model Router
Purpose: Intelligent model selection based on user keys, persona, and task type
"""

import json
import logging
from pathlib import Path
from typing import Dict, Optional, Tuple, List
from enum import Enum

logger = logging.getLogger(__name__)

class TaskType(Enum):
    CHAT = "chat"
    CODE = "code"
    FIRELANE = "firelane"
    CREATIVE = "creative"
    ANALYSIS = "analysis"

class ModelRouter:
    """Routes requests to appropriate AI model based on availability and preferences"""
    
    def __init__(self, settings_path: Path = None, personas_path: Path = None):
        self.settings_path = settings_path or Path('cat_chat_settings.json')
        self.personas_path = personas_path or Path('../frontend/src/data/personas.json')
        self.available_models = {}
        self.claude_missing_warning = False
        self.settings = self._load_settings()
        self.personas = self._load_personas()
        
    def _load_settings(self) -> Dict:
        """Load CAT CHAT settings including tone/fluff/filter dials"""
        try:
            if self.settings_path.exists():
                with open(self.settings_path, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load settings: {e}")
        
        # Default settings
        return {
            "tone": 5,  # 1-10 scale
            "fluff_level": 3,  # 1-5 scale
            "filter_level": 2,  # 1-3 scale
            "use_memory": True,
            "model_locks": {},
            "tier": "free"
        }
    
    def _load_personas(self) -> Dict:
        """Load persona definitions"""
        try:
            if self.personas_path.exists():
                with open(self.personas_path, 'r') as f:
                    data = json.load(f)
                    return data.get('personas', {})
        except Exception as e:
            logger.error(f"Failed to load personas: {e}")
        
        # Default persona
        return {
            "default": {
                "name": "Assistant",
                "preferred_model": "claude-3-opus",
                "fallback_model": "gpt-4",
                "tone": 5,
                "fluff_level": 2,
                "filter_level": 2,
                "emoji_bank": ["🤖", "💡", "✨"],
                "example_replies": ["I understand", "Let me help"]
            }
        }
    
    def check_available_models(self, api_keys: Dict) -> Dict[str, bool]:
        """Check which models are available based on API keys"""
        self.available_models = {
            # Claude models
            "claude-3-opus": bool(api_keys.get('CLAUDE_API_KEY')),
            "claude-3-sonnet": bool(api_keys.get('CLAUDE_API_KEY')),
            "claude-3-haiku": bool(api_keys.get('CLAUDE_API_KEY')),
            
            # OpenAI models
            "gpt-4": bool(api_keys.get('OPENAI_API_KEY')),
            "gpt-4-turbo": bool(api_keys.get('OPENAI_API_KEY')),
            "gpt-3.5-turbo": bool(api_keys.get('OPENAI_API_KEY')),
            
            # Specialized models
            "whisper-1": bool(api_keys.get('OPENAI_API_KEY')),
            "dall-e-3": bool(api_keys.get('OPENAI_API_KEY')),
        }
        
        # Set warning flag if Claude is missing but preferred
        if not self.available_models.get('claude-3-opus') and not self.available_models.get('claude-3-sonnet'):
            self.claude_missing_warning = True
            logger.warning("Claude API key missing - will use fallback models")
        
        return self.available_models
    
    def select_model(self, 
                    task_type: TaskType,
                    persona_id: str = "default",
                    api_keys: Dict = None,
                    force_model: str = None) -> Tuple[str, Dict]:
        """
        Select best model based on task, persona, and availability
        
        Returns:
            Tuple of (model_name, routing_metadata)
        """
        # Check available models
        if api_keys:
            self.check_available_models(api_keys)
        
        # Force model if specified and available
        if force_model and self.available_models.get(force_model):
            return force_model, {
                "reason": "forced",
                "persona": persona_id,
                "task": task_type.value
            }
        
        # Get persona preferences
        persona = self.personas.get(persona_id, self.personas.get('default'))
        preferred = persona.get('preferred_model')
        fallback = persona.get('fallback_model')
        
        # Task-specific model selection
        model_preferences = self._get_task_preferences(task_type, persona)
        
        # Try models in order of preference
        for model in model_preferences:
            if self.available_models.get(model):
                return model, {
                    "reason": "task_optimized" if model != preferred else "preferred",
                    "persona": persona_id,
                    "task": task_type.value,
                    "warning": self.claude_missing_warning if 'claude' in preferred and 'gpt' in model else None
                }
        
        # Last resort fallback
        if self.available_models.get('gpt-3.5-turbo'):
            return 'gpt-3.5-turbo', {
                "reason": "last_resort",
                "persona": persona_id,
                "task": task_type.value,
                "warning": "Using basic model due to key limitations"
            }
        
        # No models available
        raise ValueError("No AI models available. Please configure API keys.")
    
    def _get_task_preferences(self, task_type: TaskType, persona: Dict) -> List[str]:
        """Get model preference order for specific task types"""
        preferred = persona.get('preferred_model', 'claude-3-opus')
        fallback = persona.get('fallback_model', 'gpt-4')
        
        # Task-specific preferences
        if task_type == TaskType.CODE:
            return [
                'claude-3-opus',  # Best for code
                'gpt-4',
                'claude-3-sonnet',
                'gpt-4-turbo',
                'gpt-3.5-turbo'
            ]
        elif task_type == TaskType.CREATIVE:
            return [
                'claude-3-opus',  # Best for creative
                'gpt-4',
                'claude-3-sonnet',
                'gpt-3.5-turbo'
            ]
        elif task_type == TaskType.FIRELANE:
            return [
                'gpt-4',  # Best for automation
                'claude-3-sonnet',
                'gpt-3.5-turbo'
            ]
        elif task_type == TaskType.ANALYSIS:
            return [
                'claude-3-opus',  # Best for analysis
                'gpt-4',
                'claude-3-sonnet',
                'gpt-4-turbo'
            ]
        else:  # CHAT
            # Use persona preferences
            return [preferred, fallback, 'gpt-4', 'claude-3-sonnet', 'gpt-3.5-turbo']
    
    def get_model_config(self, model_name: str, persona_id: str = "default") -> Dict:
        """Get configuration for selected model including tone/fluff adjustments"""
        persona = self.personas.get(persona_id, self.personas.get('default'))
        settings = self.settings
        
        # Merge persona and global settings
        tone = persona.get('tone', settings.get('tone', 5))
        fluff_level = persona.get('fluff_level', settings.get('fluff_level', 3))
        filter_level = persona.get('filter_level', settings.get('filter_level', 2))
        
        # Model-specific adjustments
        config = {
            "model": model_name,
            "temperature": self._calculate_temperature(tone, fluff_level),
            "max_tokens": self._calculate_max_tokens(model_name, fluff_level),
            "top_p": self._calculate_top_p(tone),
            "frequency_penalty": self._calculate_frequency_penalty(fluff_level),
            "presence_penalty": self._calculate_presence_penalty(tone),
            "filter_level": filter_level,
            "use_memory": settings.get('use_memory', True)
        }
        
        # Add model-specific parameters
        if 'claude' in model_name:
            config['stop_sequences'] = ["\n\nHuman:", "\n\nAssistant:"]
        elif 'gpt' in model_name:
            config['stop'] = ["\n\nUser:", "\n\nAssistant:"]
        
        return config
    
    def _calculate_temperature(self, tone: int, fluff_level: int) -> float:
        """Calculate temperature based on tone and fluff"""
        # Tone: 1 (formal) to 10 (casual)
        # Fluff: 1 (concise) to 5 (verbose)
        base_temp = 0.3 + (tone * 0.07)  # 0.3 to 1.0
        fluff_adjustment = (fluff_level - 3) * 0.1  # -0.2 to +0.2
        return min(max(base_temp + fluff_adjustment, 0.1), 1.5)
    
    def _calculate_max_tokens(self, model_name: str, fluff_level: int) -> int:
        """Calculate max tokens based on model and fluff level"""
        base_tokens = {
            "claude-3-opus": 4000,
            "claude-3-sonnet": 3000,
            "claude-3-haiku": 2000,
            "gpt-4": 3000,
            "gpt-4-turbo": 4000,
            "gpt-3.5-turbo": 2000
        }.get(model_name, 2000)
        
        # Adjust for fluff level
        fluff_multiplier = 0.6 + (fluff_level * 0.2)  # 0.8 to 1.6
        return int(base_tokens * fluff_multiplier)
    
    def _calculate_top_p(self, tone: int) -> float:
        """Calculate top_p based on tone"""
        # More casual = more diverse sampling
        return 0.7 + (tone * 0.03)  # 0.7 to 1.0
    
    def _calculate_frequency_penalty(self, fluff_level: int) -> float:
        """Calculate frequency penalty based on fluff level"""
        # Higher fluff = lower penalty (more repetition allowed)
        return 0.5 - (fluff_level * 0.08)  # 0.1 to 0.5
    
    def _calculate_presence_penalty(self, tone: int) -> float:
        """Calculate presence penalty based on tone"""
        # More casual = more topic variation
        return 0.2 + (tone * 0.05)  # 0.2 to 0.7
    
    def validate_tier_access(self, persona_id: str, user_tier: str = "free") -> bool:
        """Check if user tier allows access to persona"""
        # Free tier: First 3 personas only
        if user_tier == "free":
            persona_list = list(self.personas.keys())
            free_personas = persona_list[:3] if len(persona_list) > 3 else persona_list
            return persona_id in free_personas
        
        # Paid tiers: All personas
        return True
    
    def get_routing_stats(self) -> Dict:
        """Get statistics about model routing"""
        return {
            "available_models": self.available_models,
            "claude_missing": self.claude_missing_warning,
            "total_personas": len(self.personas),
            "settings": {
                "tone": self.settings.get('tone'),
                "fluff_level": self.settings.get('fluff_level'),
                "filter_level": self.settings.get('filter_level')
            }
        }
