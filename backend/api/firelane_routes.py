#!/usr/bin/env python3
"""
CAT CHAT Firelane Builder API Routes
Purpose: REST API for visual workflow builder
Integration: Flask Blueprint for CAT CHAT backend
"""

import logging
import json
import uuid
from flask import Blueprint, request, jsonify
from typing import Dict, Any
import traceback
import time

from firelane_builder.firelane_manager import get_firelane_manager

logger = logging.getLogger(__name__)

# Create Firelane Blueprint
firelane_bp = Blueprint('firelane', __name__, url_prefix='/api/firelane')

# === FIRELANE MANAGEMENT ROUTES ===

@firelane_bp.route('/health', methods=['GET'])
def firelane_health():
    """Check Firelane Builder system health"""
    try:
        manager = get_firelane_manager()
        plugin_count = len(manager.get_available_plugins())
        
        return jsonify({
            "status": "healthy",
            "firelane_builder": {
                "available": True,
                "plugin_count": plugin_count,
                "features": {
                    "visual_builder": True,
                    "plugin_integration": True,
                    "workflow_execution": True,
                    "template_system": True,
                    "export_import": True
                }
            },
            "timestamp": time.time()
        })
    except Exception as e:
        logger.error(f"Firelane health check failed: {e}")
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@firelane_bp.route('/plugins', methods=['GET'])
def get_available_plugins():
    """Get all available plugins for the builder"""
    try:
        manager = get_firelane_manager()
        plugins = manager.get_available_plugins()
        categories = manager.get_plugin_categories()
        
        return jsonify({
            "success": True,
            "plugins": plugins,
            "categories": categories,
            "total_count": len(plugins)
        })
    except Exception as e:
        logger.error(f"Error getting plugins: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@firelane_bp.route('/plugins/<plugin_name>', methods=['GET'])
def get_plugin_details(plugin_name: str):
    """Get detailed information about a specific plugin"""
    try:
        manager = get_firelane_manager()
        plugins = manager.get_available_plugins()
        
        if plugin_name not in plugins:
            return jsonify({
                "success": False,
                "error": f"Plugin '{plugin_name}' not found"
            }), 404
        
        return jsonify({
            "success": True,
            "plugin": plugins[plugin_name]
        })
    except Exception as e:
        logger.error(f"Error getting plugin details: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# === FIRELANE CRUD OPERATIONS ===

@firelane_bp.route('/firelanes', methods=['GET'])
def list_firelanes():
    """List all Firelanes"""
    try:
        creator = request.args.get('creator')
        manager = get_firelane_manager()
        firelanes = manager.list_firelanes(creator)
        
        return jsonify({
            "success": True,
            "firelanes": firelanes,
            "total_count": len(firelanes)
        })
    except Exception as e:
        logger.error(f"Error listing Firelanes: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@firelane_bp.route('/firelanes', methods=['POST'])
def create_firelane():
    """Create a new Firelane"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "No data provided"
            }), 400
        
        name = data.get('name')
        if not name:
            return jsonify({
                "success": False,
                "error": "Firelane name is required"
            }), 400
        
        description = data.get('description', '')
        creator = data.get('creator', 'user')
        
        manager = get_firelane_manager()
        firelane_id = manager.create_firelane(name, description, creator)
        
        return jsonify({
            "success": True,
            "firelane_id": firelane_id,
            "message": f"Firelane '{name}' created successfully"
        })
    except Exception as e:
        logger.error(f"Error creating Firelane: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@firelane_bp.route('/firelanes/<firelane_id>', methods=['GET'])
def get_firelane(firelane_id: str):
    """Get a specific Firelane"""
    try:
        manager = get_firelane_manager()
        firelane = manager.load_firelane(firelane_id)
        
        if not firelane:
            return jsonify({
                "success": False,
                "error": f"Firelane '{firelane_id}' not found"
            }), 404
        
        return jsonify({
            "success": True,
            "firelane": firelane
        })
    except Exception as e:
        logger.error(f"Error getting Firelane: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@firelane_bp.route('/firelanes/<firelane_id>', methods=['PUT'])
def update_firelane(firelane_id: str):
    """Update a Firelane"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "No data provided"
            }), 400
        
        # Ensure the ID matches
        data['id'] = firelane_id
        
        manager = get_firelane_manager()
        success = manager.save_firelane(data)
        
        if success:
            return jsonify({
                "success": True,
                "message": f"Firelane '{firelane_id}' updated successfully"
            })
        else:
            return jsonify({
                "success": False,
                "error": "Failed to update Firelane"
            }), 500
    except Exception as e:
        logger.error(f"Error updating Firelane: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@firelane_bp.route('/firelanes/<firelane_id>', methods=['DELETE'])
def delete_firelane(firelane_id: str):
    """Delete a Firelane"""
    try:
        manager = get_firelane_manager()
        success = manager.delete_firelane(firelane_id)
        
        if success:
            return jsonify({
                "success": True,
                "message": f"Firelane '{firelane_id}' deleted successfully"
            })
        else:
            return jsonify({
                "success": False,
                "error": "Firelane not found or could not be deleted"
            }), 404
    except Exception as e:
        logger.error(f"Error deleting Firelane: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# === FIRELANE EXECUTION ===

@firelane_bp.route('/firelanes/<firelane_id>/execute', methods=['POST'])
def execute_firelane(firelane_id: str):
    """Execute a Firelane workflow"""
    try:
        data = request.get_json() or {}
        initial_inputs = data.get('inputs', {})
        
        manager = get_firelane_manager()
        result = manager.execute_firelane(firelane_id, initial_inputs)
        
        if result.get('success'):
            return jsonify(result)
        else:
            return jsonify(result), 500
    except Exception as e:
        logger.error(f"Error executing Firelane: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500

@firelane_bp.route('/firelanes/<firelane_id>/validate', methods=['POST'])
def validate_firelane(firelane_id: str):
    """Validate a Firelane structure"""
    try:
        manager = get_firelane_manager()
        firelane_data = manager.load_firelane(firelane_id)
        
        if not firelane_data:
            return jsonify({
                "success": False,
                "error": f"Firelane '{firelane_id}' not found"
            }), 404
        
        validation_result = manager.validate_firelane(firelane_data)
        
        return jsonify({
            "success": True,
            "validation": validation_result
        })
    except Exception as e:
        logger.error(f"Error validating Firelane: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# === TEMPLATES AND PRESETS ===

@firelane_bp.route('/templates', methods=['GET'])
def get_templates():
    """Get available Firelane templates"""
    try:
        manager = get_firelane_manager()
        templates = manager.get_templates()
        
        return jsonify({
            "success": True,
            "templates": templates,
            "total_count": len(templates)
        })
    except Exception as e:
        logger.error(f"Error getting templates: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@firelane_bp.route('/templates/<template_name>/create', methods=['POST'])
def create_from_template(template_name: str):
    """Create a new Firelane from a template"""
    try:
        data = request.get_json() or {}
        
        manager = get_firelane_manager()
        templates = manager.get_templates()
        
        # Find the template
        template = None
        for t in templates:
            if t.get('name', '').lower().replace(' ', '_') == template_name:
                template = t
                break
        
        if not template:
            return jsonify({
                "success": False,
                "error": f"Template '{template_name}' not found"
            }), 404
        
        # Create Firelane from template
        name = data.get('name', f"{template['name']} - Copy")
        description = data.get('description', template.get('description', ''))
        creator = data.get('creator', 'user')
        
        firelane_id = manager.create_firelane(name, description, creator)
        
        # Load the created Firelane and update with template steps
        firelane_data = manager.load_firelane(firelane_id)
        
        # Convert template steps to full step format
        steps = []
        for i, step_template in enumerate(template.get('steps', [])):
            step = {
                "id": f"step_{i+1}",
                "plugin": step_template.get('plugin', ''),
                "name": step_template.get('name', f"Step {i+1}"),
                "inputs": step_template.get('inputs', {}),
                "outputs": step_template.get('outputs', {}),
                "position": step_template.get('position', {"x": 100 + (i * 200), "y": 100}),
                "connections": step_template.get('connections', []),
                "condition": step_template.get('condition')
            }
            steps.append(step)
        
        firelane_data['steps'] = steps
        firelane_data['metadata'] = {
            "created_from_template": template_name,
            "template_category": template.get('category', 'General')
        }
        
        manager.save_firelane(firelane_data)
        
        return jsonify({
            "success": True,
            "firelane_id": firelane_id,
            "firelane": firelane_data,
            "message": f"Firelane created from template '{template['name']}'"
        })
    except Exception as e:
        logger.error(f"Error creating from template: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# === BUILDER UTILITIES ===

@firelane_bp.route('/builder/suggest', methods=['POST'])
def suggest_next_steps():
    """Suggest next steps for workflow building"""
    try:
        data = request.get_json()
        current_steps = data.get('steps', [])
        context = data.get('context', '')
        
        # Simple suggestion logic - can be enhanced with AI
        suggestions = []
        
        if not current_steps:
            suggestions = [
                {
                    "plugin": "openai",
                    "reason": "Start with AI content generation",
                    "confidence": 0.9
                },
                {
                    "plugin": "claude", 
                    "reason": "Begin with AI analysis",
                    "confidence": 0.8
                }
            ]
        else:
            last_step = current_steps[-1] if current_steps else {}
            last_plugin = last_step.get('plugin', '')
            
            if last_plugin in ['openai', 'claude']:
                suggestions = [
                    {
                        "plugin": "notion",
                        "reason": "Save AI output to Notion",
                        "confidence": 0.8
                    },
                    {
                        "plugin": "slack",
                        "reason": "Share AI output to team",
                        "confidence": 0.7
                    },
                    {
                        "plugin": "email",
                        "reason": "Send AI output via email",
                        "confidence": 0.6
                    }
                ]
        
        return jsonify({
            "success": True,
            "suggestions": suggestions[:5]  # Limit to top 5
        })
    except Exception as e:
        logger.error(f"Error suggesting steps: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@firelane_bp.route('/builder/auto-connect', methods=['POST'])
def auto_connect_steps():
    """Automatically suggest connections between steps"""
    try:
        data = request.get_json()
        steps = data.get('steps', [])
        
        suggestions = []
        
        for i, step in enumerate(steps):
            for j, other_step in enumerate(steps):
                if i != j:
                    # Simple connection logic based on plugin compatibility
                    if _can_connect(step, other_step):
                        suggestions.append({
                            "from_step": step.get('id'),
                            "to_step": other_step.get('id'),
                            "reason": f"Output from {step.get('plugin')} can be used by {other_step.get('plugin')}",
                            "confidence": 0.7
                        })
        
        return jsonify({
            "success": True,
            "connection_suggestions": suggestions
        })
    except Exception as e:
        logger.error(f"Error suggesting connections: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

def _can_connect(step1: Dict, step2: Dict) -> bool:
    """Simple logic to determine if two steps can be connected"""
    plugin1 = step1.get('plugin', '')
    plugin2 = step2.get('plugin', '')
    
    # AI outputs can connect to most plugins
    if plugin1 in ['openai', 'claude', 'anthropic']:
        return plugin2 not in ['openai', 'claude', 'anthropic']
    
    # Data sources can connect to processing/output plugins
    if plugin1 in ['github', 'notion', 'airtable']:
        return plugin2 in ['openai', 'claude', 'slack', 'email']
    
    return False

# === EXPORT/IMPORT ===

@firelane_bp.route('/firelanes/<firelane_id>/export', methods=['GET'])
def export_firelane(firelane_id: str):
    """Export Firelane as JSON for sharing"""
    try:
        manager = get_firelane_manager()
        firelane_data = manager.load_firelane(firelane_id)
        
        if not firelane_data:
            return jsonify({
                "success": False,
                "error": f"Firelane '{firelane_id}' not found"
            }), 404
        
        # Clean up the data for export
        export_data = firelane_data.copy()
        export_data['exported_at'] = time.time()
        export_data['export_version'] = "1.0"
        
        return jsonify({
            "success": True,
            "export_data": export_data
        })
    except Exception as e:
        logger.error(f"Error exporting Firelane: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@firelane_bp.route('/firelanes/import', methods=['POST'])
def import_firelane():
    """Import a Firelane from JSON"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "No data provided"
            }), 400
        
        import_data = data.get('firelane_data')
        if not import_data:
            return jsonify({
                "success": False,
                "error": "No firelane_data provided"
            }), 400
        
        # Validate the import data
        manager = get_firelane_manager()
        validation = manager.validate_firelane(import_data)
        
        if not validation['valid']:
            return jsonify({
                "success": False,
                "error": "Invalid Firelane data",
                "validation_errors": validation['errors']
            }), 400
        
        # Create new Firelane with imported data
        import_data['id'] = str(uuid.uuid4())  # Generate new ID
        import_data['created_at'] = time.time()
        import_data['updated_at'] = time.time()
        import_data['creator'] = data.get('creator', 'imported')
        
        success = manager.save_firelane(import_data)
        
        if success:
            return jsonify({
                "success": True,
                "firelane_id": import_data['id'],
                "message": f"Firelane '{import_data['name']}' imported successfully"
            })
        else:
            return jsonify({
                "success": False,
                "error": "Failed to save imported Firelane"
            }), 500
    except Exception as e:
        logger.error(f"Error importing Firelane: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# === ERROR HANDLERS ===

@firelane_bp.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "error": "Firelane Builder endpoint not found"
    }), 404

@firelane_bp.errorhandler(500)
def internal_error(error):
    return jsonify({
        "success": False,
        "error": "Internal Firelane Builder error"
    }), 500

# Register with main app
def register_firelane_routes(app):
    """Register Firelane Builder routes with Flask app"""
    app.register_blueprint(firelane_bp)
    logger.info("✅ Firelane Builder routes registered")
