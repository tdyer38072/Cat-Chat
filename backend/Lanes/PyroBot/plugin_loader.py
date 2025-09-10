
import os
import json

PLUGIN_CONFIG_PATH = os.path.join(os.path.dirname(__file__), "plugins", "plugin_config.json")

def load_plugin_config():
    if os.path.exists(PLUGIN_CONFIG_PATH):
        with open(PLUGIN_CONFIG_PATH, "r") as f:
            return json.load(f)
    return {}

def get_active_plugin(name=None):
    config = load_plugin_config()
    plugin_name = name or config.get("default_plugin")
    plugin_path = os.path.join(os.path.dirname(__file__), "plugins", f"{plugin_name}_plugin.py")

    if not os.path.exists(plugin_path):
        return None

    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(plugin_name, plugin_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    except Exception as e:
        print(f"Plugin load error: {e}")
        return None

def run_plugin(plugin_name, config):
    plugin = get_active_plugin(plugin_name)
    if plugin and hasattr(plugin, "run_plugin"):
        return plugin.run_plugin(config)
    return { "status": "error", "message": f"Plugin '{plugin_name}' not found or invalid." }
