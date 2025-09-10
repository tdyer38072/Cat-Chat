#!/usr/bin/env python3
"""
Plugin Routes Blueprint
Plugin management and execution
"""

from flask import Blueprint, request, jsonify, current_app
from datetime import datetime
from pathlib import Path
import json
import logging
import importlib.util
import sys

plugin_bp = Blueprint('plugins', __name__)
logger = logging.getLogger(__name__)

# Access control
def require_token():
    """Check for valid access token"""
    import os
    valid_tokens = os.getenv("ACCESS_TOKENS", "CATCHATPRO2025").split(",")
    
    token = (
        request.args.get("access_token") or
        (request.get_json(silent=True) or {}).get("access_token")
    )
    
    return token in valid_tokens

@plugin_bp.route('/')
def list_plugins():
    """List all available plugins"""
    try:
        plugins_dir = Path("plugins")
        
        if not plugins_dir.exists():
            return jsonify({
                "plugins": [],
                "message": "No plugins directory found"
            })
        
        plugins = []
        
        # Scan for plugin files
        for plugin_file in plugins_dir.glob("*_plugin.py"):
            plugin_id = plugin_file.stem.replace("_plugin", "")
            
            try:
                # Try to load plugin metadata
                spec = importlib.util.spec_from_file_location(plugin_id, plugin_file)
                module = importlib.util.module_from_spec(spec)
                
                # Get basic plugin info
                plugin_info = {
                    "id": plugin_id,
                    "name": plugin_id.replace("_", " ").title(),
                    "file": str(plugin_file),
                    "available": True,
                    "last_modified": datetime.fromtimestamp(
                        plugin_file.stat().st_mtime
                    ).isoformat()
                }
                
                # Try to get plugin metadata if available
                try:
                    spec.loader.exec_module(module)
                    
                    # Check for metadata attributes
                    if hasattr(module, '__version__'):
                        plugin_info['version'] = module.__version__
                    if hasattr(module, '__description__'):
                        plugin_info['description'] = module.__description__
                    if hasattr(module, '__author__'):
                        plugin_info['author'] = module.__author__
                    if hasattr(module, '__requirements__'):
                        plugin_info['requirements'] = module.__requirements__
                    
                    # Check if plugin has required methods
                    if hasattr(module, 'process') or hasattr(module, 'run'):
                        plugin_info['executable'] = True
                    else:
                        plugin_info['executable'] = False
                        plugin_info['warning'] = "No process() or run() method found"
                        
                except Exception as e:
                    plugin_info['available'] = False
                    plugin_info['error'] = f"Failed to load: {str(e)}"
                
                plugins.append(plugin_info)
                
            except Exception as e:
                logger.warning(f"Could not inspect plugin {plugin_file}: {e}")
                plugins.append({
                    "id": plugin_id,
                    "name": plugin_id.replace("_", " ").title(),
                    "file": str(plugin_file),
                    "available": False,
                    "error": str(e)
                })
        
        return jsonify({
            "plugins": plugins,
            "total_count": len(plugins),
            "available_count": len([p for p in plugins if p.get('available', False)]),
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"List plugins error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Failed to list plugins"
        }), 500

@plugin_bp.route('/<plugin_id>')
def get_plugin_info(plugin_id):
    """Get detailed information about a specific plugin"""
    try:
        plugins_dir = Path("plugins")
        plugin_file = plugins_dir / f"{plugin_id}_plugin.py"
        
        if not plugin_file.exists():
            return jsonify({
                "error": "Plugin not found",
                "plugin_id": plugin_id,
                "expected_file": str(plugin_file)
            }), 404
        
        plugin_info = {
            "id": plugin_id,
            "name": plugin_id.replace("_", " ").title(),
            "file": str(plugin_file),
            "file_size": plugin_file.stat().st_size,
            "last_modified": datetime.fromtimestamp(
                plugin_file.stat().st_mtime
            ).isoformat(),
            "available": False
        }
        
        # Load plugin and extract metadata
        try:
            spec = importlib.util.spec_from_file_location(plugin_id, plugin_file)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            plugin_info['available'] = True
            
            # Extract metadata
            metadata_attrs = ['__version__', '__description__', '__author__', '__requirements__']
            for attr in metadata_attrs:
                if hasattr(module, attr):
                    key = attr.replace('__', '').replace('_', '')
                    plugin_info[key] = getattr(module, attr)
            
            # Check methods
            methods = []
            if hasattr(module, 'process'):
                methods.append('process')
            if hasattr(module, 'run'):
                methods.append('run')
            
            plugin_info['methods'] = methods
            plugin_info['executable'] = len(methods) > 0
            
            # Get docstring
            if module.__doc__:
                plugin_info['documentation'] = module.__doc__.strip()
            
        except Exception as e:
            plugin_info['error'] = f"Failed to load plugin: {str(e)}"
            plugin_info['available'] = False
        
        return jsonify({
            "plugin": plugin_info,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Get plugin info error: {e}")
        return jsonify({
            "error": str(e),
            "message": f"Failed to get plugin info for: {plugin_id}"
        }), 500

@plugin_bp.route('/<plugin_id>/execute', methods=['POST'])
def execute_plugin(plugin_id):
    """Execute a plugin with provided payload"""
    try:
        if not require_token():
            return jsonify({"error": "Unauthorized. Valid access token required."}), 403
        
        data = request.get_json() or {}
        payload = data.get('payload', {})
        task_type = data.get('task_type', 'general')
        timeout = int(data.get('timeout', 30))
        
        if timeout < 1 or timeout > 300:  # Max 5 minutes
            timeout = 30
        
        plugins_dir = Path("plugins")
        plugin_file = plugins_dir / f"{plugin_id}_plugin.py"
        
        if not plugin_file.exists():
            return jsonify({
                "error": "Plugin not found",
                "plugin_id": plugin_id
            }), 404
        
        # Load and execute plugin
        try:
            spec = importlib.util.spec_from_file_location(plugin_id, plugin_file)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            execution_start = datetime.now()
            
            # Try different execution methods
            result = None
            method_used = None
            
            if hasattr(module, 'process'):
                # Enhanced plugin with process method
                result = module.process(task_type, payload)
                method_used = 'process'
                
            elif hasattr(module, 'run'):
                # Simple plugin with run method
                result = module.run(payload)
                method_used = 'run'
                
            else:
                return jsonify({
                    "error": "Plugin not executable",
                    "message": "Plugin must have either process() or run() method"
                }), 400
            
            execution_time = (datetime.now() - execution_start).total_seconds()
            
            # Log execution
            logger.info(f"Plugin executed: {plugin_id} in {execution_time:.2f}s")
            
            return jsonify({
                "status": "Plugin executed successfully",
                "plugin_id": plugin_id,
                "task_type": task_type,
                "method_used": method_used,
                "execution_time_seconds": execution_time,
                "result": result,
                "timestamp": datetime.now().isoformat()
            })
            
        except Exception as e:
            logger.error(f"Plugin execution failed: {plugin_id} - {e}")
            return jsonify({
                "error": f"Plugin execution failed: {str(e)}",
                "plugin_id": plugin_id,
                "task_type": task_type
            }), 500
        
    except ValueError:
        return jsonify({
            "error": "Invalid parameter",
            "message": "Timeout must be a valid number"
        }), 400
    except Exception as e:
        logger.error(f"Execute plugin error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Plugin execution failed"
        }), 500

@plugin_bp.route('/openai', methods=['POST'])
def execute_openai_plugin():
    """Execute OpenAI plugin (convenience endpoint)"""
    try:
        if not require_token():
            return jsonify({"error": "Unauthorized. Valid access token required."}), 403
        
        data = request.get_json() or {}
        
        # Forward to main plugin execution with openai plugin
        return execute_plugin('openai')
        
    except Exception as e:
        logger.error(f"OpenAI plugin execution error: {e}")
        return jsonify({
            "error": str(e),
            "message": "OpenAI plugin execution failed"
        }), 500

@plugin_bp.route('/claude', methods=['POST'])
def execute_claude_plugin():
    """Execute Claude plugin (convenience endpoint)"""
    try:
        if not require_token():
            return jsonify({"error": "Unauthorized. Valid access token required."}), 403
        
        data = request.get_json() or {}
        
        # Forward to main plugin execution with claude plugin
        return execute_plugin('claude')
        
    except Exception as e:
        logger.error(f"Claude plugin execution error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Claude plugin execution failed"
        }), 500

@plugin_bp.route('/config')
def get_plugin_config():
    """Get plugin configuration"""
    try:
        config_file = Path("plugins/plugin_config.json")
        
        if not config_file.exists():
            # Return default config
            default_config = {
                "plugins": {
                    "openai": {
                        "enabled": True,
                        "priority": 1,
                        "fallback_for": ["claude"]
                    },
                    "claude": {
                        "enabled": True,
                        "priority": 2,
                        "fallback_for": []
                    }
                },
                "global_settings": {
                    "timeout": 30,
                    "max_retries": 3,
                    "enable_fallback": True
                }
            }
            return jsonify({
                "config": default_config,
                "source": "default",
                "message": "Using default configuration"
            })
        
        # Load existing config
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            return jsonify({
                "config": config,
                "source": "file",
                "config_file": str(config_file),
                "last_modified": datetime.fromtimestamp(
                    config_file.stat().st_mtime
                ).isoformat()
            })
            
        except Exception as e:
            logger.error(f"Failed to load plugin config: {e}")
            return jsonify({
                "error": "Failed to load plugin configuration",
                "message": str(e)
            }), 500
        
    except Exception as e:
        logger.error(f"Get plugin config error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Failed to get plugin configuration"
        }), 500

@plugin_bp.route('/config', methods=['POST'])
def update_plugin_config():
    """Update plugin configuration"""
    try:
        if not require_token():
            return jsonify({"error": "Unauthorized. Valid access token required."}), 403
        
        data = request.get_json() or {}
        new_config = data.get('config', {})
        
        if not new_config:
            return jsonify({
                "error": "No configuration provided"
            }), 400
        
        config_file = Path("plugins/plugin_config.json")
        config_file.parent.mkdir(exist_ok=True)
        
        # Add metadata
        new_config['_metadata'] = {
            "updated_at": datetime.now().isoformat(),
            "version": "2.0"
        }
        
        # Save configuration
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(new_config, f, indent=2, ensure_ascii=False)
            
            logger.info("Plugin configuration updated")
            
            return jsonify({
                "status": "Plugin configuration updated",
                "config": new_config,
                "config_file": str(config_file)
            })
            
        except Exception as e:
            logger.error(f"Failed to save plugin config: {e}")
            return jsonify({
                "error": "Failed to save plugin configuration",
                "message": str(e)
            }), 500
        
    except Exception as e:
        logger.error(f"Update plugin config error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Failed to update plugin configuration"
        }), 500

@plugin_bp.route('/logs')
def get_plugin_logs():
    """Get plugin execution logs"""
    try:
        limit = int(request.args.get('limit', 50))
        plugin_id = request.args.get('plugin_id')
        
        if limit < 1 or limit > 500:
            limit = 50
        
        # Check for plugin log file
        log_file = Path("plugins/plugin_log.json")
        
        if not log_file.exists():
            return jsonify({
                "logs": [],
                "message": "No plugin logs found",
                "log_file": str(log_file)
            })
        
        # Load and filter logs
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                all_logs = json.load(f)
            
            # Filter by plugin_id if specified
            if plugin_id:
                filtered_logs = [
                    log for log in all_logs 
                    if log.get('plugin_id') == plugin_id
                ]
            else:
                filtered_logs = all_logs
            
            # Apply limit
            recent_logs = filtered_logs[-limit:] if len(filtered_logs) > limit else filtered_logs
            
            return jsonify({
                "logs": recent_logs,
                "total_logs": len(all_logs),
                "filtered_logs": len(filtered_logs),
                "returned_logs": len(recent_logs),
                "plugin_filter": plugin_id,
                "log_file": str(log_file)
            })
            
        except Exception as e:
            logger.error(f"Failed to load plugin logs: {e}")
            return jsonify({
                "error": "Failed to load plugin logs",
                "message": str(e)
            }), 500
        
    except ValueError:
        return jsonify({
            "error": "Invalid parameter",
            "message": "Limit must be a valid number"
        }), 400
    except Exception as e:
        logger.error(f"Get plugin logs error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Failed to get plugin logs"
        }), 500
