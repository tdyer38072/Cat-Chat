# === plugin_router.py ===
# 📁 Location: backend/
# 🔍 Purpose: Main plugin routing and dispatch system with enhanced reasoning
# =====================================================

"""
CAT CHAT Plugin Router
Handles routing of requests to appropriate plugins based on:
- Active persona preferences
- User tier and available keys
- Tone/fluff settings
- Fallback logic when primary model unavailable
- Enhanced reasoning integration
"""

from flask import Blueprint, request, jsonify, current_app
import os
import json
import logging
import time
from pathlib import Path
from typing import Dict, Any, Optional

# Initialize logger first
logger = logging.getLogger(__name__)

# **RESTORED: Advanced routing system with reasoning enhancement**
try:
    from deprecated.enhanced_plugin_router import EnhancedPluginRouter, initialize_enhanced_router, run_plugin_enhanced
    ENHANCED_AVAILABLE = True
    logger.info("✅ Enhanced plugin routing available")
except ImportError:
    ENHANCED_AVAILABLE = False
    logger.warning("Enhanced plugin routing not available")

# Check for brain integration
try:
    from enterprise_brain.hierarchical_brain_manager import HierarchicalBrainManager
    BRAIN_AVAILABLE = True
    logger.info("✅ Brain integration available")
except ImportError:
    BRAIN_AVAILABLE = False
    logger.warning("Brain integration not available")

# Check for instant brain
try:
    # Placeholder for instant brain integration
    INSTANT_BRAIN_AVAILABLE = False
    logger.info("⚡ Instant brain checking...")
except:
    INSTANT_BRAIN_AVAILABLE = False

# Create blueprint
plugin_bp = Blueprint('plugin_bp', __name__, url_prefix='/plugin')

class PluginRouter:
    """Central plugin routing manager with enhanced reasoning"""
    
    def __init__(self, memory_manager=None, plugin_loader=None):
        self.plugin_config = self._load_plugin_config()
        self.personas = self._load_personas()
        self.settings = self._load_settings()
        self.tier = os.getenv("CAT_TIER", "lite")  # Default to lite tier
        
        # **RESTORED: Advanced routing setup with reasoning enhancement**
        self.memory_manager = memory_manager
        self.plugin_loader = plugin_loader
        
        # Initialize enhanced router if available
        self.enhanced_router = None
        self.brain_manager = None
        
        if ENHANCED_AVAILABLE and memory_manager:
            try:
                self.enhanced_router = initialize_enhanced_router(plugin_loader, memory_manager)
                logger.info("🧠 Enhanced plugin routing initialized")
            except Exception as e:
                logger.warning(f"Enhanced router initialization failed: {e}")
        
        if BRAIN_AVAILABLE:
            try:
                # Brain integration would go here if enabled
                logger.info("🧠 Brain integration available but not activated")
            except Exception as e:
                logger.warning(f"Brain integration failed: {e}")
        
        logger.info("🤖 Advanced plugin routing system ready")
        
    def _load_plugin_config(self) -> Dict:
        """Load plugin configuration"""
        config_path = Path('backend/plugins/plugin_config.json')
        if not config_path.exists():
            # Create default config if doesn't exist
            default_config = {
                "claude": {
                    "enabled": True,
                    "tier_required": "pro",
                    "fallback_allowed": False,
                    "preferred_tasks": ["chat", "longform", "persona"],
                    "max_tokens": 4096,
                    "temperature": 0.7
                },
                "openai": {
                    "enabled": True,
                    "tier_required": "lite",
                    "fallback_allowed": True,
                    "preferred_tasks": ["code", "tools", "fallback"],
                    "max_tokens": 2048,
                    "temperature": 0.5
                },
                "api": {
                    "enabled": True,
                    "tier_required": "lite",
                    "allow_byok": True
                }
            }
            config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(config_path, 'w') as f:
                json.dump(default_config, f, indent=2)
            return default_config
            
        with open(config_path, 'r') as f:
            return json.load(f)
    
    def _load_personas(self) -> Dict:
        """Load persona configurations"""
        persona_path = Path('frontend/src/data/personas.json')
        if persona_path.exists():
            with open(persona_path, 'r') as f:
                data = json.load(f)
                # Convert list to dict for easier lookup
                return {p['name']: p for p in data.get('personas', [])}
        return {}
    
    def _load_settings(self) -> Dict:
        """Load CAT CHAT settings"""
        settings_path = Path('frontend/cat_chat_settings.json')
        if settings_path.exists():
            with open(settings_path, 'r') as f:
                return json.load(f)
        return {}
    
    def get_user_tier(self) -> str:
        """Get current user tier"""
        # Check for BYOK keys first
        has_openai_key = bool(os.getenv("OPENAI_API_KEY"))
        has_claude_key = bool(os.getenv("CLAUDE_API_KEY"))
        
        if has_openai_key and has_claude_key:
            return "pro"  # Both keys = pro tier
        elif has_openai_key or has_claude_key:
            return "lite"  # One key = lite tier
            
        # Fall back to environment setting
        return os.getenv("CAT_TIER", "lite")
    
    def check_tier_access(self, plugin_name: str, user_tier: str) -> bool:
        """Check if user tier has access to plugin"""
        plugin_conf = self.plugin_config.get(plugin_name, {})
        required_tier = plugin_conf.get('tier_required', 'lite')
        
        tier_levels = {'lite': 1, 'pro': 2, 'agency': 3}
        user_level = tier_levels.get(user_tier, 1)
        required_level = tier_levels.get(required_tier, 1)
        
        return user_level >= required_level
    
    def route_to_plugin(self, task_type: str, payload: Dict) -> Dict:
        """Route request to appropriate plugin based on task and settings"""
        try:
            # Get active persona settings first
            persona_name = payload.get('persona', 'Daemon Girl')
            persona = self.personas.get(persona_name, {})
            
            # Get user tier
            user_tier = self.get_user_tier()
            
            # Determine preferred model from persona
            preferred_model = persona.get('preferred_model', 'openai')
            fallback_model = persona.get('fallback_model', 'claude')
            
            # Map model to plugin
            model_to_plugin = {
                'claude': 'claude',
                'gpt-4o': 'openai',
                'gpt-4-turbo': 'openai',
                'openai': 'openai'
            }
            
            primary_plugin = model_to_plugin.get(preferred_model, 'openai')
            fallback_plugin = model_to_plugin.get(fallback_model, 'claude')
            
            # **RESTORED: Advanced routing with reasoning enhancement**
            reasoning_enhanced = False
            brain_enhanced = False
            
            # Try enhanced routing first if available
            if self.enhanced_router and ENHANCED_AVAILABLE:
                try:
                    enhanced_result = self.enhanced_router.route_plugin_call(primary_plugin, payload.copy())
                    if enhanced_result and not enhanced_result.get('error'):
                        reasoning_enhanced = True
                        logger.info(f"🧠 Enhanced routing successful for {primary_plugin}")
                        return enhanced_result
                except Exception as e:
                    logger.warning(f"Enhanced routing failed, falling back to standard: {e}")
            
            # Brain integration placeholder
            if BRAIN_AVAILABLE and not reasoning_enhanced:
                try:
                    # Brain enhancement would go here
                    brain_enhanced = False  # Placeholder
                except Exception as e:
                    logger.warning(f"Brain integration error: {e}")
            
            # Check tier access for primary plugin
            if not self.check_tier_access(primary_plugin, user_tier):
                logger.warning(f"User tier {user_tier} cannot access {primary_plugin}")
                # Try fallback
                if self.check_tier_access(fallback_plugin, user_tier):
                    primary_plugin = fallback_plugin
                else:
                    return {
                        "error": "locked",
                        "message": f"🔒 {task_type} requires {self.plugin_config.get(primary_plugin, {}).get('tier_required', 'pro')} tier or higher",
                        "tier_required": self.plugin_config.get(primary_plugin, {}).get('tier_required', 'pro'),
                        "affiliate_url": self.settings.get('affiliate', {}).get('workspace_upgrade')
                    }
            
            # Add persona settings to payload
            payload['tone'] = persona.get('tone', 'directive')
            payload['fluff_level'] = persona.get('fluff_level', 1)
            payload['filter_level'] = persona.get('filter_level', 'pg')
            payload['emoji_bank'] = persona.get('emoji_bank', [])
            payload['task_type'] = task_type
            
            # **RESTORED: Advanced routing with fallback to standard**
            
            # Standard routing
            if primary_plugin == 'claude':
                from plugins.claude_plugin import ClaudePlugin
                plugin = ClaudePlugin()
                return plugin.process(task_type, payload)
            elif primary_plugin == 'openai':
                from plugins.openai_plugin import OpenAIPlugin
                plugin = OpenAIPlugin()
                return plugin.process(task_type, payload)
            else:
                return {"error": f"Unknown plugin: {primary_plugin}"}
                
        except Exception as e:
            logger.error(f"Plugin routing error: {e}")
            return {"error": str(e)}

# Initialize router - will be set up properly in app.py with memory_manager
router = None

def initialize_router(memory_manager=None, plugin_loader=None):
    """Initialize router with enhanced capabilities"""
    global router
    router = PluginRouter(memory_manager, plugin_loader)
    return router

def run_plugin(plugin_id: str, payload: Dict) -> Dict:
    """Main entry point for plugin execution"""
    # Ensure router is initialized
    if router is None:
        return {"error": "Plugin router not initialized"}
        
    # Log plugin usage
    log_plugin_usage(plugin_id, router.get_user_tier())
    
    # Handle special plugin routes
    if plugin_id == "api":
        from plugins.plugin_api import handle_api_request
        return handle_api_request(payload)
    
    # Determine task type from plugin_id or payload
    task_type = payload.get('task_type', plugin_id)
    
    # Route through main router (sync version)
    return router.route_to_plugin(task_type, payload)

def log_plugin_usage(plugin_name: str, tier: str):
    """Log plugin usage for analytics"""
    try:
        log_entry = {
            'event': 'plugin_used',
            'plugin': plugin_name,
            'tier': tier,
            'timestamp': time.time()
        }
        
        # Load existing logs
        log_file = Path('backend/plugin_log.json')
        logs = []
        if log_file.exists():
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if content:
                        logs = json.loads(content)
                    else:
                        logs = []
            except (json.JSONDecodeError, UnicodeDecodeError) as e:
                logger.warning(f"Plugin log corrupted, starting fresh: {e}")
                logs = []
        
        # Add new log entry
        logs.append(log_entry)
        
        # Keep only last 1000 entries (reduced for stability)
        if len(logs) > 1000:
            logs = logs[-1000:]
        
        # Save logs safely
        log_file.parent.mkdir(parents=True, exist_ok=True)
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(logs, f, indent=2, ensure_ascii=False)
            
    except Exception as e:
        logger.error(f"Failed to log plugin usage: {e}")
        # Don't re-raise to avoid breaking request flow

@plugin_bp.route("/<plugin_id>", methods=["POST"])
def plugin_api(plugin_id):
    """Flask route handler for plugin API"""
    try:
        payload = request.get_json() or {}
        
        # Add access token if present
        access_token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if access_token:
            payload['access_token'] = access_token
        
        result = run_plugin(plugin_id, payload)
        
        # Check for tier lock
        if isinstance(result, dict) and result.get("error") == "locked":
            return jsonify(result), 403
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Plugin API error: {e}")
        return jsonify({"error": str(e)}), 500

# Additional utility functions
def get_available_plugins(user_tier: str = None) -> Dict:
    """Get list of available plugins for user tier"""
    if user_tier is None:
        user_tier = router.get_user_tier()
    
    available = {}
    for plugin_name, config in router.plugin_config.items():
        if router.check_tier_access(plugin_name, user_tier):
            available[plugin_name] = {
                'enabled': config.get('enabled', True),
                'tasks': config.get('preferred_tasks', [])
            }
    
    return available

def update_plugin_config(plugin_name: str, updates: Dict) -> bool:
    """Update plugin configuration"""
    try:
        if plugin_name in router.plugin_config:
            router.plugin_config[plugin_name].update(updates)
            
            # Save to file
            config_path = Path('backend/plugins/plugin_config.json')
            with open(config_path, 'w') as f:
                json.dump(router.plugin_config, f, indent=2)
            
            return True
    except Exception as e:
        logger.error(f"Failed to update plugin config: {e}")
    
    return False

def smart_plugin_dispatch(request_data, plugin_config, user_tier):
    """Smart dispatch based on task type and plugin capabilities"""
    task_type = request_data.get("task", "").lower()
    active_plugins = [k for k, v in plugin_config.items()
                      if v.get("enabled") and v.get("tier_required") in [user_tier, "lite", "pro", "agency"]]

    candidates = []
    for pid in active_plugins:
        if task_type in plugin_config[pid].get("preferred_tasks", []):
            candidates.append(pid)

    if candidates:
        return candidates[0]  # First matching plugin
    else:
        # Default fallback by task type
        if task_type in ["chat", "write", "persona", "longform"]:
            return "claude" if "claude" in active_plugins else "openai"
        if task_type in ["code", "tool", "summarize"]:
            return "openai" if "openai" in active_plugins else "claude"
        return "openai"

def chain_plugins(primary_output, chained_plugin, memory_manager):
    """Chain multiple plugins together"""
    try:
        from plugin_loader import PluginLoader
        # Get the plugin instance
        plugin_loader = PluginLoader()
        plugin_instance = plugin_loader.get_plugin(chained_plugin)
        if plugin_instance:
            if hasattr(plugin_instance, "process"):
                return plugin_instance.process("chain", {"input": primary_output})
            elif hasattr(plugin_instance, "run"):
                return plugin_instance.run({"input": primary_output})
    except Exception as e:
        return {"error": f"Chained plugin failed: {e}"}

def execute_plugin_chain(plugin_id: str, payload: Dict) -> Dict:
    """Execute a chain of plugins"""
    # Check for chained plugins in payload
    chained_plugins = payload.get('chained_plugins', [])
    
    # Execute primary plugin
    result = run_plugin(plugin_id, payload)
    
    # If chaining requested, execute chain
    if chained_plugins and isinstance(result, dict) and not result.get('error'):
        for next_plugin in chained_plugins:
            # Pass the result as input to next plugin
            chain_payload = {
                'input': result,
                'original_payload': payload,
                'chain_position': chained_plugins.index(next_plugin) + 1
            }
            result = run_plugin(next_plugin, chain_payload)
            
            # Break chain on error
            if isinstance(result, dict) and result.get('error'):
                break
    
    return result
