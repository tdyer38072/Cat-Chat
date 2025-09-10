#!/usr/bin/env python3
"""
Theme Routes Blueprint
Visual theme management and customization
"""

from flask import Blueprint, request, jsonify, current_app
from datetime import datetime
from pathlib import Path
import json
import logging

theme_bp = Blueprint('themes', __name__)
logger = logging.getLogger(__name__)

@theme_bp.route('/')
def get_themes():
    """Get all available themes with detailed information"""
    try:
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if not enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available",
                "message": "Theme system requires enhanced memory"
            }), 503
        
        # Get themes from enhanced memory service
        themes = enhanced_memory.get_themes()
        
        # If no themes found, try to load directly from file
        if not themes or not themes.get('themes'):
            try:
                theme_file = Path("cat_chat_themes.json")
                if theme_file.exists():
                    with open(theme_file, 'r', encoding='utf-8') as f:
                        themes = json.load(f)
            except Exception as e:
                logger.warning(f"Could not load themes file: {e}")
                themes = {"themes": []}
        
        # Get current active theme
        current_theme = None
        try:
            settings_file = Path("cat_chat_settings.json")
            if settings_file.exists():
                with open(settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                    current_theme = settings.get('active_theme', 'default')
        except Exception as e:
            logger.warning(f"Could not load settings: {e}")
        
        # Enhance theme data with metadata
        theme_list = themes.get('themes', [])
        for theme in theme_list:
            theme['is_active'] = theme.get('id', theme.get('name')) == current_theme
            if 'created_at' not in theme:
                theme['created_at'] = datetime.now().isoformat()
        
        return jsonify({
            "themes": theme_list,
            "total_count": len(theme_list),
            "current_theme": current_theme,
            "categories": list(set(theme.get('category', 'general') for theme in theme_list)),
            "enhanced_memory": True,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Get themes error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Failed to retrieve themes"
        }), 500

@theme_bp.route('/<theme_id>')
def get_theme(theme_id):
    """Get detailed information about a specific theme"""
    try:
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if not enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available"
            }), 503
        
        themes = enhanced_memory.get_themes()
        
        # Search for the specific theme
        theme_list = themes.get('themes', [])
        theme = None
        
        for t in theme_list:
            if (t.get('id') == theme_id or 
                t.get('name', '').lower().replace(' ', '_') == theme_id.lower() or
                t.get('name', '').lower() == theme_id.lower()):
                theme = t
                break
        
        if not theme:
            available_themes = [t.get('id', t.get('name', 'unnamed')) for t in theme_list]
            return jsonify({
                "error": "Theme not found",
                "theme_id": theme_id,
                "available_themes": available_themes
            }), 404
        
        # Check if theme is currently active
        current_theme = None
        try:
            settings_file = Path("cat_chat_settings.json")
            if settings_file.exists():
                with open(settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                    current_theme = settings.get('active_theme')
        except Exception as e:
            logger.warning(f"Could not load current theme: {e}")
        
        theme['is_active'] = (theme.get('id', theme.get('name')) == current_theme)
        
        return jsonify({
            "theme": theme,
            "theme_id": theme_id,
            "is_current": theme['is_active'],
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Get theme error: {e}")
        return jsonify({
            "error": str(e),
            "message": f"Failed to retrieve theme: {theme_id}"
        }), 500

@theme_bp.route('/apply', methods=['POST'])
def apply_theme():
    """Apply a theme and save to user settings"""
    try:
        data = request.get_json() or {}
        theme_id = data.get('theme_id', '').strip()
        user_id = data.get('user_id', 'default')
        
        if not theme_id:
            return jsonify({
                "error": "No theme_id provided"
            }), 400
        
        # Verify theme exists
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if enhanced_memory:
            themes = enhanced_memory.get_themes()
            theme_list = themes.get('themes', [])
            
            theme_exists = any(
                t.get('id') == theme_id or t.get('name', '').lower() == theme_id.lower()
                for t in theme_list
            )
            
            if not theme_exists:
                available_themes = [t.get('id', t.get('name', 'unnamed')) for t in theme_list]
                return jsonify({
                    "error": "Theme not found",
                    "theme_id": theme_id,
                    "available_themes": available_themes
                }), 404
        
        # Load current settings
        settings_file = Path("cat_chat_settings.json")
        settings = {}
        
        if settings_file.exists():
            try:
                with open(settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
            except Exception as e:
                logger.warning(f"Could not load existing settings: {e}")
                settings = {}
        
        # Update theme setting
        previous_theme = settings.get('active_theme', 'default')
        settings['active_theme'] = theme_id
        settings['theme_applied_at'] = datetime.now().isoformat()
        settings['theme_applied_by'] = user_id
        
        # Save updated settings
        try:
            with open(settings_file, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Theme applied: {theme_id} for user: {user_id}")
            
            return jsonify({
                "status": "Theme applied successfully",
                "theme_id": theme_id,
                "user_id": user_id,
                "previous_theme": previous_theme,
                "applied_at": settings['theme_applied_at'],
                "settings_saved": True
            })
            
        except Exception as e:
            logger.error(f"Failed to save theme settings: {e}")
            return jsonify({
                "error": "Failed to save theme settings",
                "message": str(e)
            }), 500
        
    except Exception as e:
        logger.error(f"Apply theme error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Failed to apply theme"
        }), 500

@theme_bp.route('/current')
def get_current_theme():
    """Get the currently active theme"""
    try:
        settings_file = Path("cat_chat_settings.json")
        current_theme_id = 'default'
        applied_at = None
        applied_by = None
        
        if settings_file.exists():
            try:
                with open(settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                    current_theme_id = settings.get('active_theme', 'default')
                    applied_at = settings.get('theme_applied_at')
                    applied_by = settings.get('theme_applied_by')
            except Exception as e:
                logger.warning(f"Could not load current theme settings: {e}")
        
        # Get full theme details
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        current_theme_details = None
        
        if enhanced_memory:
            themes = enhanced_memory.get_themes()
            theme_list = themes.get('themes', [])
            
            for theme in theme_list:
                if (theme.get('id') == current_theme_id or 
                    theme.get('name', '').lower() == current_theme_id.lower()):
                    current_theme_details = theme
                    break
        
        return jsonify({
            "current_theme": {
                "id": current_theme_id,
                "details": current_theme_details,
                "applied_at": applied_at,
                "applied_by": applied_by
            },
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Get current theme error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Failed to get current theme"
        }), 500

@theme_bp.route('/search', methods=['POST'])
def search_themes():
    """Search themes by name, description, or category"""
    try:
        data = request.get_json() or {}
        query = data.get('query', '').strip().lower()
        category = data.get('category')
        color = data.get('color')
        
        if not query and not category and not color:
            return jsonify({
                "error": "At least one search parameter required",
                "parameters": ["query", "category", "color"]
            }), 400
        
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if not enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available"
            }), 503
        
        themes = enhanced_memory.get_themes()
        theme_list = themes.get('themes', [])
        
        matching_themes = []
        
        for theme in theme_list:
            match = True
            
            # Text query matching
            if query:
                searchable_text = ' '.join([
                    theme.get('name', '').lower(),
                    theme.get('description', '').lower(),
                    theme.get('category', '').lower(),
                    ' '.join(theme.get('tags', [])).lower() if theme.get('tags') else ''
                ])
                if query not in searchable_text:
                    match = False
            
            # Category filtering
            if category and theme.get('category', '').lower() != category.lower():
                match = False
            
            # Color filtering
            if color and theme.get('primary_color', '').lower() != color.lower():
                match = False
            
            if match:
                matching_themes.append(theme)
        
        return jsonify({
            "query": query,
            "filters": {
                "category": category,
                "color": color
            },
            "matches": matching_themes,
            "count": len(matching_themes),
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Search themes error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Theme search failed"
        }), 500
