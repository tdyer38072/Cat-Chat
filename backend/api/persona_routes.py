#!/usr/bin/env python3
"""
Persona Routes Blueprint
Personality management and persona operations
"""

from flask import Blueprint, request, jsonify, current_app
from datetime import datetime
import logging

persona_bp = Blueprint('personas', __name__)
logger = logging.getLogger(__name__)

@persona_bp.route('/')
def get_personas():
    """Get all available personas with detailed information"""
    try:
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if not enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available",
                "message": "Persona system requires enhanced memory"
            }), 503
        
        # Get personas from enhanced memory
        personas = enhanced_memory.get_personas()
        
        # Format personas for API response
        formatted_personas = []
        
        if isinstance(personas, list):
            formatted_personas = personas
        elif isinstance(personas, dict):
            # Convert dict format to list format
            for persona_id, persona_data in personas.items():
                persona_entry = {
                    "id": persona_id,
                    **persona_data
                }
                formatted_personas.append(persona_entry)
        
        # Add metadata for each persona
        for persona in formatted_personas:
            if 'created_at' not in persona:
                persona['created_at'] = datetime.now().isoformat()
            if 'type' not in persona:
                persona['type'] = 'chat'
            if 'active' not in persona:
                persona['active'] = True
        
        return jsonify({
            "personas": formatted_personas,
            "total_count": len(formatted_personas),
            "active_count": len([p for p in formatted_personas if p.get('active', True)]),
            "enhanced_memory": True,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Get personas error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Failed to retrieve personas"
        }), 500

@persona_bp.route('/<persona_id>')
def get_persona(persona_id):
    """Get detailed information about a specific persona"""
    try:
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if not enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available"
            }), 503
        
        personas = enhanced_memory.get_personas()
        persona = None
        
        # Find the specific persona
        if isinstance(personas, list):
            persona = next((p for p in personas if p.get('id') == persona_id or p.get('name', '').lower() == persona_id.lower()), None)
        elif isinstance(personas, dict):
            persona = personas.get(persona_id)
            if persona:
                persona['id'] = persona_id
        
        if not persona:
            return jsonify({
                "error": "Persona not found",
                "persona_id": persona_id,
                "available_personas": list(personas.keys()) if isinstance(personas, dict) else [p.get('id', p.get('name')) for p in personas]
            }), 404
        
        # Add usage statistics if available
        persona_stats = {
            "usage_count": 0,
            "last_used": None,
            "conversations_count": 0
        }
        
        # TODO: Get actual usage stats from memory system
        # For now, provide basic persona information
        
        return jsonify({
            "persona": persona,
            "persona_id": persona_id,
            "statistics": persona_stats,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Get persona error: {e}")
        return jsonify({
            "error": str(e),
            "message": f"Failed to retrieve persona: {persona_id}"
        }), 500

@persona_bp.route('/<persona_id>/activate', methods=['POST'])
def activate_persona(persona_id):
    """Activate a persona for a user session"""
    try:
        data = request.get_json() or {}
        user_id = data.get('user_id', 'default')
        
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if not enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available"
            }), 503
        
        # Verify persona exists
        personas = enhanced_memory.get_personas()
        persona_exists = False
        
        if isinstance(personas, list):
            persona_exists = any(p.get('id') == persona_id or p.get('name', '').lower() == persona_id.lower() for p in personas)
        elif isinstance(personas, dict):
            persona_exists = persona_id in personas
        
        if not persona_exists:
            return jsonify({
                "error": "Persona not found",
                "persona_id": persona_id
            }), 404
        
        # TODO: Store active persona in user session/settings
        # For now, just confirm activation
        
        return jsonify({
            "status": "activated",
            "persona_id": persona_id,
            "user_id": user_id,
            "message": f"Persona '{persona_id}' activated for user '{user_id}'",
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Activate persona error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Failed to activate persona"
        }), 500

@persona_bp.route('/active')
def get_active_personas():
    """Get currently active personas across all users"""
    try:
        # TODO: Implement tracking of active personas
        # For now, return mock data
        
        active_personas = {
            "default": {
                "active_users": ["default"],
                "last_activated": datetime.now().isoformat()
            }
        }
        
        return jsonify({
            "active_personas": active_personas,
            "total_active": len(active_personas),
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Get active personas error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Failed to get active personas"
        }), 500

@persona_bp.route('/search', methods=['POST'])
def search_personas():
    """Search for personas by name, traits, or description"""
    try:
        data = request.get_json() or {}
        query = data.get('query', '').strip().lower()
        category = data.get('category')  # Filter by category
        active_only = data.get('active_only', False)
        
        if not query:
            return jsonify({
                "error": "No search query provided"
            }), 400
        
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if not enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available"
            }), 503
        
        personas = enhanced_memory.get_personas()
        
        # Convert to list format for searching
        persona_list = []
        if isinstance(personas, list):
            persona_list = personas
        elif isinstance(personas, dict):
            persona_list = [{"id": k, **v} for k, v in personas.items()]
        
        # Search through personas
        matching_personas = []
        
        for persona in persona_list:
            # Skip inactive personas if active_only is True
            if active_only and not persona.get('active', True):
                continue
            
            # Category filtering
            if category and persona.get('category', '').lower() != category.lower():
                continue
            
            # Text matching
            searchable_text = ' '.join([
                persona.get('name', '').lower(),
                persona.get('description', '').lower(),
                ' '.join(persona.get('traits', [])).lower(),
                persona.get('tone', '').lower()
            ])
            
            if query in searchable_text:
                matching_personas.append(persona)
        
        return jsonify({
            "query": query,
            "matches": matching_personas,
            "count": len(matching_personas),
            "filters": {
                "category": category,
                "active_only": active_only
            },
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Search personas error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Persona search failed"
        }), 500

@persona_bp.route('/categories')
def get_persona_categories():
    """Get available persona categories"""
    try:
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if not enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available"
            }), 503
        
        personas = enhanced_memory.get_personas()
        
        # Extract categories
        categories = set()
        
        if isinstance(personas, list):
            for persona in personas:
                if 'category' in persona:
                    categories.add(persona['category'])
        elif isinstance(personas, dict):
            for persona_data in personas.values():
                if 'category' in persona_data:
                    categories.add(persona_data['category'])
        
        # Add default categories if none found
        if not categories:
            categories = {'general', 'professional', 'creative', 'technical'}
        
        return jsonify({
            "categories": sorted(list(categories)),
            "count": len(categories),
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Get persona categories error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Failed to get persona categories"
        }), 500

@persona_bp.route('/validate/<persona_id>')
def validate_persona(persona_id):
    """Validate that a persona is properly configured"""
    try:
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if not enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available"
            }), 503
        
        personas = enhanced_memory.get_personas()
        persona = None
        
        # Find the persona
        if isinstance(personas, list):
            persona = next((p for p in personas if p.get('id') == persona_id), None)
        elif isinstance(personas, dict):
            persona = personas.get(persona_id)
        
        if not persona:
            return jsonify({
                "valid": False,
                "error": "Persona not found"
            }), 404
        
        # Validation checks
        validation_results = {
            "valid": True,
            "checks": {
                "has_name": bool(persona.get('name')),
                "has_description": bool(persona.get('description')),
                "has_tone": bool(persona.get('tone')),
                "is_active": persona.get('active', True),
                "has_valid_type": persona.get('type', 'chat') in ['chat', 'code', 'creative', 'analysis']
            },
            "warnings": [],
            "errors": []
        }
        
        # Check for issues
        if not validation_results["checks"]["has_name"]:
            validation_results["errors"].append("Missing persona name")
        if not validation_results["checks"]["has_description"]:
            validation_results["warnings"].append("Missing persona description")
        if not validation_results["checks"]["has_tone"]:
            validation_results["warnings"].append("Missing tone specification")
        
        # Overall validity
        validation_results["valid"] = len(validation_results["errors"]) == 0
        
        return jsonify({
            "persona_id": persona_id,
            "validation": validation_results,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Validate persona error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Persona validation failed"
        }), 500
