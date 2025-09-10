#!/usr/bin/env python3
"""
CAT CHAT Plugin Loader
Purpose: Dynamic plugin loading and management system with bundle support
"""

import os
import sys
import json
import importlib
import importlib.util
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List
import inspect
import hashlib
import time

logger = logging.getLogger(__name__)

class PluginLoader:
    """Dynamic plugin loader for CAT CHAT with bundle support"""
    
    def __init__(self, plugins_dir: Path = None, memory_manager=None):
        self.plugins_dir = Path(plugins_dir or 'plugins')
        self.memory_manager = memory_manager
        self.plugins = {}
        self.plugin_configs = {}
        self.plugin_bundles = {}
        self.plugin_metadata = {}
        self.load_errors = []
        self.user_bundles = []  # Purchased bundles
        
        # Ensure plugins directory exists
        self.plugins_dir.mkdir(exist_ok=True)
        
        # Add plugins directory to path
        if str(self.plugins_dir) not in sys.path:
            sys.path.insert(0, str(self.plugins_dir))
        
        # Load configurations
        self._load_configurations()
        
        logger.info(f"Plugin loader initialized with directory: {self.plugins_dir}")
    
    def _load_configurations(self):
        """Load plugin configs and bundles"""
        # Load plugin configurations
        self._load_plugin_configs()
        
        # Load bundle definitions
        self._load_bundles()
        
        # Load user's purchased bundles
        self._load_user_bundles()
    
    def _load_bundles(self):
        """Load bundle definitions"""
        bundle_file = Path('backend/plugin_bundles.json')
        if bundle_file.exists():
            try:
                with open(bundle_file, 'r') as f:
                    data = json.load(f)
                    self.plugin_bundles = data.get('bundles', {})
                    logger.info(f"Loaded {len(self.plugin_bundles)} bundle definitions")
            except Exception as e:
                logger.error(f"Failed to load bundles: {e}")
    
    def _load_user_bundles(self):
        """Load user's purchased bundles"""
        # Check memory or environment for purchased bundles
        if self.memory_manager:
            user_data = self.memory_manager.memory.get('user_preferences', {})
            self.user_bundles = user_data.get('purchased_bundles', [])
        
        # Also check environment variable
        env_bundles = os.getenv('CAT_BUNDLES', '')
        if env_bundles:
            self.user_bundles.extend(env_bundles.split(','))
        
        self.user_bundles = list(set(self.user_bundles))  # Remove duplicates
        if self.user_bundles:
            logger.info(f"User has access to bundles: {self.user_bundles}")
    
    def is_plugin_unlocked(self, plugin_name: str) -> bool:
        """Check if plugin is unlocked via bundle or individual purchase"""
        plugin_config = self.plugin_configs.get(plugin_name, {})
        
        # Check if enabled by default
        if plugin_config.get('enabled', False):
            return True
        
        # Check if tier is 'purchase' and user has bundle
        if plugin_config.get('tier_required') == 'purchase':
            bundle = plugin_config.get('bundle')
            if bundle and bundle in self.user_bundles:
                return True
        
        return False
    
    def load_all_plugins(self) -> Dict[str, Any]:
        """Load all plugins from the plugins directory"""
        logger.info("Loading all plugins...")
        
        # Load plugin configurations
        self._load_plugin_configs()
        
        # Find all Python files in plugins directory
        plugin_files = list(self.plugins_dir.glob('*_plugin.py'))
        plugin_files.extend(list(self.plugins_dir.glob('*_api.py')))
        
        for plugin_file in plugin_files:
            if plugin_file.name.startswith('__'):
                continue
            
            plugin_name = plugin_file.stem
            
            # Check if plugin is enabled
            if not self._is_plugin_enabled(plugin_name):
                logger.info(f"Skipping disabled plugin: {plugin_name}")
                continue
            
            try:
                self.load_plugin(plugin_name)
            except Exception as e:
                logger.error(f"Failed to load plugin {plugin_name}: {e}")
                self.load_errors.append({
                    'plugin': plugin_name,
                    'error': str(e),
                    'timestamp': time.time()
                })
        
        logger.info(f"Loaded {len(self.plugins)} plugins successfully")
        if self.load_errors:
            logger.warning(f"Failed to load {len(self.load_errors)} plugins")
        
        return self.plugins
    
    def load_plugin(self, plugin_name: str) -> Optional[Any]:
        """Load a specific plugin"""
        try:
            # Find plugin file
            plugin_file = None
            for suffix in ['_plugin.py', '_api.py', '.py']:
                potential_file = self.plugins_dir / f"{plugin_name}{suffix if not plugin_name.endswith(suffix[:-3]) else '.py'}"
                if potential_file.exists():
                    plugin_file = potential_file
                    break
            
            if not plugin_file or not plugin_file.exists():
                raise FileNotFoundError(f"Plugin file not found: {plugin_name}")
            
            logger.debug(f"Loading plugin from: {plugin_file}")
            
            # Generate module name
            module_name = f"plugins.{plugin_file.stem}"
            
            # Load module
            spec = importlib.util.spec_from_file_location(module_name, plugin_file)
            if not spec or not spec.loader:
                raise ImportError(f"Failed to create spec for {plugin_file}")
            
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)
            
            # Find plugin class or initialize function
            plugin_instance = None
            
            # Look for a class that ends with 'Plugin' or 'API'
            for name, obj in inspect.getmembers(module):
                if inspect.isclass(obj) and (name.endswith('Plugin') or name.endswith('API')):
                    # Instantiate the plugin class
                    plugin_config = self.plugin_configs.get(plugin_name, {})
                    
                    # Check if class needs memory_manager
                    if 'memory_manager' in inspect.signature(obj.__init__).parameters:
                        plugin_instance = obj(memory_manager=self.memory_manager, **plugin_config)
                    else:
                        plugin_instance = obj(**plugin_config)
                    
                    logger.info(f"Loaded plugin class: {name}")
                    break
            
            # If no class found, look for init function
            if not plugin_instance and hasattr(module, 'init_plugin'):
                plugin_config = self.plugin_configs.get(plugin_name, {})
                plugin_instance = module.init_plugin(**plugin_config)
                logger.info(f"Loaded plugin via init function: {plugin_name}")
            
            # If still no plugin, use module itself
            if not plugin_instance:
                plugin_instance = module
                logger.info(f"Loaded plugin as module: {plugin_name}")
            
            # Store plugin
            self.plugins[plugin_name] = plugin_instance
            
            # Store metadata
            self.plugin_metadata[plugin_name] = {
                'file': str(plugin_file),
                'loaded_at': time.time(),
                'hash': self._get_file_hash(plugin_file),
                'version': getattr(plugin_instance, '__version__', '1.0.0'),
                'description': getattr(plugin_instance, '__description__', 'No description'),
                'author': getattr(plugin_instance, '__author__', 'Unknown')
            }
            
            # Call plugin initialization if available
            if hasattr(plugin_instance, 'on_load'):
                plugin_instance.on_load()
            
            logger.info(f"Successfully loaded plugin: {plugin_name}")
            return plugin_instance
            
        except Exception as e:
            logger.error(f"Error loading plugin {plugin_name}: {e}")
            raise
    
    def unload_plugin(self, plugin_name: str) -> bool:
        """Unload a specific plugin"""
        try:
            if plugin_name not in self.plugins:
                logger.warning(f"Plugin not loaded: {plugin_name}")
                return False
            
            plugin = self.plugins[plugin_name]
            
            # Call cleanup if available
            if hasattr(plugin, 'on_unload'):
                plugin.on_unload()
            
            # Remove from plugins
            del self.plugins[plugin_name]
            
            # Remove from metadata
            if plugin_name in self.plugin_metadata:
                del self.plugin_metadata[plugin_name]
            
            # Remove from sys.modules
            module_name = f"plugins.{plugin_name}"
            if module_name in sys.modules:
                del sys.modules[module_name]
            
            logger.info(f"Unloaded plugin: {plugin_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error unloading plugin {plugin_name}: {e}")
            return False
    
    def reload_plugin(self, plugin_name: str) -> bool:
        """Reload a specific plugin"""
        try:
            logger.info(f"Reloading plugin: {plugin_name}")
            
            # Unload first
            if plugin_name in self.plugins:
                self.unload_plugin(plugin_name)
            
            # Load again
            self.load_plugin(plugin_name)
            
            return True
            
        except Exception as e:
            logger.error(f"Error reloading plugin {plugin_name}: {e}")
            return False
    
    def reload_all(self) -> Dict[str, bool]:
        """Reload all plugins"""
        results = {}
        
        # Get current plugin list
        current_plugins = list(self.plugins.keys())
        
        for plugin_name in current_plugins:
            results[plugin_name] = self.reload_plugin(plugin_name)
        
        # Load any new plugins
        self.load_all_plugins()
        
        return results
    
    def get_plugin(self, plugin_name: str) -> Optional[Any]:
        """Get a specific plugin instance"""
        return self.plugins.get(plugin_name)
    
    def call_plugin_method(self, plugin_name: str, method_name: str, *args, **kwargs) -> Any:
        """Call a method on a specific plugin"""
        plugin = self.get_plugin(plugin_name)
        if not plugin:
            raise ValueError(f"Plugin not found: {plugin_name}")
        
        if not hasattr(plugin, method_name):
            raise AttributeError(f"Plugin {plugin_name} has no method {method_name}")
        
        method = getattr(plugin, method_name)
        if not callable(method):
            raise TypeError(f"{method_name} is not callable on plugin {plugin_name}")
        
        return method(*args, **kwargs)
    
    def broadcast_event(self, event_name: str, data: Dict = None) -> Dict[str, Any]:
        """Broadcast an event to all plugins"""
        results = {}
        
        for plugin_name, plugin in self.plugins.items():
            try:
                # Check if plugin handles this event
                handler_name = f"on_{event_name}"
                if hasattr(plugin, handler_name):
                    handler = getattr(plugin, handler_name)
                    if callable(handler):
                        results[plugin_name] = handler(data or {})
                        logger.debug(f"Plugin {plugin_name} handled event {event_name}")
                        
            except Exception as e:
                logger.error(f"Plugin {plugin_name} error handling event {event_name}: {e}")
                results[plugin_name] = {'error': str(e)}
        
        return results
    
    def _load_plugin_configs(self):
        """Load plugin configurations"""
        config_file = self.plugins_dir / 'plugin_config.json'
        
        try:
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    self.plugin_configs = json.load(f)
                logger.info(f"Loaded plugin configs from {config_file}")
        except Exception as e:
            logger.error(f"Failed to load plugin configs: {e}")
            self.plugin_configs = {}
        
        # Load API keys
        api_keys_file = self.plugins_dir / 'api_keys.json'
        try:
            if api_keys_file.exists():
                with open(api_keys_file, 'r', encoding='utf-8') as f:
                    api_keys = json.load(f)
                    # Merge API keys into plugin configs
                    for plugin_name, keys in api_keys.items():
                        if plugin_name not in self.plugin_configs:
                            self.plugin_configs[plugin_name] = {}
                        self.plugin_configs[plugin_name].update(keys)
                logger.info("Loaded API keys")
        except Exception as e:
            logger.error(f"Failed to load API keys: {e}")
    
    def _is_plugin_enabled(self, plugin_name: str) -> bool:
        """Check if a plugin is enabled"""
        # Check plugin config
        plugin_config = self.plugin_configs.get(plugin_name, {})
        if 'enabled' in plugin_config:
            return plugin_config['enabled']
        
        # Check memory settings if available
        if self.memory_manager:
            plugin_settings = self.memory_manager.memory.get('plugins', {}).get(plugin_name, {})
            if 'enabled' in plugin_settings:
                return plugin_settings['enabled']
        
        # Default to enabled
        return True
    
    def _get_file_hash(self, filepath: Path) -> str:
        """Get hash of a file for change detection"""
        try:
            with open(filepath, 'rb') as f:
                return hashlib.md5(f.read()).hexdigest()
        except:
            return ''
    
    def get_plugin_info(self, plugin_name: str) -> Optional[Dict]:
        """Get information about a plugin"""
        if plugin_name not in self.plugins:
            return None
        
        plugin = self.plugins[plugin_name]
        metadata = self.plugin_metadata.get(plugin_name, {})
        
        info = {
            'name': plugin_name,
            'loaded': True,
            'enabled': self._is_plugin_enabled(plugin_name),
            'metadata': metadata,
            'methods': [],
            'events': []
        }
        
        # List available methods
        for name, method in inspect.getmembers(plugin, predicate=inspect.ismethod):
            if not name.startswith('_'):
                info['methods'].append(name)
        
        # List event handlers
        for name in dir(plugin):
            if name.startswith('on_'):
                info['events'].append(name[3:])  # Remove 'on_' prefix
        
        return info
    
    def get_all_plugin_info(self) -> Dict[str, Dict]:
        """Get information about all plugins"""
        info = {}
        for plugin_name in self.plugins:
            info[plugin_name] = self.get_plugin_info(plugin_name)
        return info
    
    def check_dependencies(self, plugin_name: str) -> Dict[str, bool]:
        """Check if plugin dependencies are met"""
        results = {}
        plugin = self.get_plugin(plugin_name)
        
        if not plugin:
            return results
        
        # Check for requirements attribute
        if hasattr(plugin, '__requirements__'):
            requirements = plugin.__requirements__
            for req in requirements:
                try:
                    __import__(req)
                    results[req] = True
                except ImportError:
                    results[req] = False
                    logger.warning(f"Plugin {plugin_name} missing requirement: {req}")
        
        return results
    
    def get_plugin_stats(self) -> Dict:
        """Get overall plugin statistics"""
        return {
            'total_plugins': len(self.plugins),
            'enabled_plugins': len([p for p in self.plugins if self._is_plugin_enabled(p)]),
            'load_errors': len(self.load_errors),
            'plugin_list': list(self.plugins.keys())
        }