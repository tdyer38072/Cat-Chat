#!/usr/bin/env python3
"""
Settings Routes Blueprint
User settings and preferences management
"""

from flask import Blueprint, request, jsonify, current_app
from datetime import datetime
from pathlib import Path
import json
import logging

settings_bp = Blueprint('settings', __name__)
logger = logging.getLogger(__name__)

@settings_bp.route('/', methods=['GET'])
def get_settings():
    """Get current user settings"""
    try:
        settings_file = Path("cat_chat_settings.json")
        
        # Default settings
        default_settings = {
            "tone": 5,
            "fluff_level": 3,
            "filter_level": 2,
            "use_memory": True,
            "enable_prediction": True,
            "enable_consolidation": True,
            "enable_quality_control": True,
            "active_theme": "default",
            "active_persona": "default",
            "user_preferences": {},
            "last_updated": None
        }
        
        if settings_file.exists():
            try:
                with open(settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                # Merge with defaults to ensure all keys exist
                for key, value in default_settings.items():
                    if key not in settings:
                        settings[key] = value
            except Exception as e:
                logger.error(f"Failed to load settings file: {e}")
                settings = default_settings
        else:
            settings = default_settings
        
        return jsonify({
            "settings": settings,
            "status": "success"
        })
        
    except Exception as e:
        logger.error(f"Get settings error: {e}")
        return jsonify({"error": str(e)}), 500

@settings_bp.route('/', methods=['POST'])
def update_settings():
    """Update user settings"""
    try:
        data = request.get_json() or {}
        
        # Load current settings
        settings_file = Path("cat_chat_settings.json")
        settings = {}
        
        if settings_file.exists():
            try:
                with open(settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
            except Exception as e:
                logger.warning(f"Failed to load existing settings: {e}")
        
        # Update with new data
        settings.update(data)
        settings['last_updated'] = datetime.now().isoformat()
        
        # Validate settings
        if 'tone' in settings:
            settings['tone'] = max(1, min(10, int(settings['tone'])))
        if 'fluff_level' in settings:
            settings['fluff_level'] = max(1, min(10, int(settings['fluff_level'])))
        if 'filter_level' in settings:
            settings['filter_level'] = max(1, min(10, int(settings['filter_level'])))
        
        # Save settings
        with open(settings_file, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Settings updated: {list(data.keys())}")
        
        return jsonify({
            "status": "success",
            "message": "Settings updated successfully",
            "updated_keys": list(data.keys()),
            "settings": settings
        })
        
    except Exception as e:
        logger.error(f"Update settings error: {e}")
        return jsonify({"error": str(e)}), 500

@settings_bp.route('/reset', methods=['POST'])
def reset_settings():
    """Reset settings to defaults"""
    try:
        default_settings = {
            "tone": 5,
            "fluff_level": 3,
            "filter_level": 2,
            "use_memory": True,
            "enable_prediction": True,
            "enable_consolidation": True,
            "enable_quality_control": True,
            "active_theme": "default",
            "active_persona": "default",
            "user_preferences": {},
            "last_updated": datetime.now().isoformat()
        }
        
        settings_file = Path("cat_chat_settings.json")
        with open(settings_file, 'w', encoding='utf-8') as f:
            json.dump(default_settings, f, indent=2, ensure_ascii=False)
        
        logger.info("Settings reset to defaults")
        
        return jsonify({
            "status": "success",
            "message": "Settings reset to defaults",
            "settings": default_settings
        })
        
    except Exception as e:
        logger.error(f"Reset settings error: {e}")
        return jsonify({"error": str(e)}), 500

@settings_bp.route('/export', methods=['GET'])
def export_settings():
    """Export settings as JSON"""
    try:
        settings_file = Path("cat_chat_settings.json")
        
        if not settings_file.exists():
            return jsonify({"error": "No settings file found"}), 404
        
        with open(settings_file, 'r', encoding='utf-8') as f:
            settings = json.load(f)
        
        return jsonify({
            "status": "success",
            "export_timestamp": datetime.now().isoformat(),
            "settings": settings
        })
        
    except Exception as e:
        logger.error(f"Export settings error: {e}")
        return jsonify({"error": str(e)}), 500

@settings_bp.route('/import', methods=['POST'])
def import_settings():
    """Import settings from JSON"""
    try:
        data = request.get_json() or {}
        imported_settings = data.get('settings', {})
        
        if not imported_settings:
            return jsonify({"error": "No settings data provided"}), 400
        
        # Add import timestamp
        imported_settings['last_updated'] = datetime.now().isoformat()
        imported_settings['imported_at'] = datetime.now().isoformat()
        
        # Save imported settings
        settings_file = Path("cat_chat_settings.json")
        with open(settings_file, 'w', encoding='utf-8') as f:
            json.dump(imported_settings, f, indent=2, ensure_ascii=False)
        
        logger.info("Settings imported successfully")
        
        return jsonify({
            "status": "success",
            "message": "Settings imported successfully",
            "imported_keys": list(imported_settings.keys())
        })
        
    except Exception as e:
        logger.error(f"Import settings error: {e}")
        return jsonify({"error": str(e)}), 500
