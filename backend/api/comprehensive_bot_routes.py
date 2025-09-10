#!/usr/bin/env python3
"""
🤖 CAT CHAT COMPREHENSIVE BOT API ROUTES
Purpose: Complete API integration for ALL bot types and capabilities
Features: Unified bot management, capability-based routing, emergency systems
"""

import os
import json
import logging
from flask import Blueprint, request, jsonify, current_app
from datetime import datetime
from pathlib import Path

# Import the comprehensive bot ecosystem
try:
    from backend.security.comprehensive_bot_ecosystem import (
        create_comprehensive_bot_ecosystem,
        execute_bot_by_capability,
        emergency_panic_button,
        BotCapability,
        BotCategory,
        EmergencyLevel
    )
    ECOSYSTEM_AVAILABLE = True
except ImportError:
    ECOSYSTEM_AVAILABLE = False

logger = logging.getLogger(__name__)
comprehensive_bot_bp = Blueprint('comprehensive_bots', __name__)

# Global ecosystem instance
_bot_ecosystem = None

def get_bot_ecosystem():
    """Get or create the bot ecosystem instance"""
    global _bot_ecosystem
    if _bot_ecosystem is None and ECOSYSTEM_AVAILABLE:
        catchat_root = Path(current_app.root_path).parent if current_app else Path.cwd()
        _bot_ecosystem = create_comprehensive_bot_ecosystem(catchat_root)
    return _bot_ecosystem

# === EMERGENCY ENDPOINTS ===

@comprehensive_bot_bp.route('/emergency/oh-shit-button', methods=['POST'])
def emergency_oh_shit_button():
    """🚨 THE OH SHIT BUTTON - Ultimate emergency response"""
    try:
        data = request.json or {}
        user_message = data.get('message', 'Emergency situation detected')
        emergency_level = data.get('level', 'critical')
        
        # Convert string level to enum
        level_map = {
            'minor': EmergencyLevel.MINOR,
            'major': EmergencyLevel.MAJOR,
            'critical': EmergencyLevel.CRITICAL,
            'catastrophic': EmergencyLevel.CATASTROPHIC
        }
        
        emergency_level_enum = level_map.get(emergency_level.lower(), EmergencyLevel.CRITICAL)
        
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({
                'error': 'Bot ecosystem not available',
                'fallback_message': 'Please restart CAT CHAT and contact support immediately'
            }), 503
        
        # ACTIVATE THE OH SHIT BUTTON
        logger.critical(f"🚨 OH SHIT BUTTON ACTIVATED: {user_message}")
        
        result = ecosystem.oh_shit_button(user_message, emergency_level_enum)
        
        return jsonify({
            'status': 'emergency_activated',
            'result': result,
            'user_message': result.get('user_message', 'Emergency response activated'),
            'emergency_id': result.get('emergency_id'),
            'system_restored': result.get('system_restored', False),
            'bots_activated': result.get('bots_activated', 0)
        })
        
    except Exception as e:
        logger.critical(f"OH SHIT BUTTON FAILED: {e}")
        
        # NUCLEAR FALLBACK
        return jsonify({
            'status': 'emergency_system_failed',
            'message': 'Emergency system failed - manual intervention required immediately',
            'emergency_contact': 'Contact support@catchat.com',
            'error': str(e)
        }), 500

@comprehensive_bot_bp.route('/emergency/status', methods=['GET'])
def emergency_status():
    """Get emergency system status"""
    try:
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        status = ecosystem.get_comprehensive_status()
        
        return jsonify({
            'emergency_ready': True,
            'emergency_active': status.get('emergency_active', False),
            'security_level': status.get('security_level', 'basic'),
            'active_security_bots': sum(
                stats['active'] for category, stats in status['categories'].items()
                if category == 'security'
            ),
            'last_emergency': None,  # Would track last emergency
            'system_health': status.get('system_health', 'unknown')
        })
        
    except Exception as e:
        logger.error(f"Emergency status error: {e}")
        return jsonify({'error': str(e)}), 500

# === BOT MANAGEMENT ENDPOINTS ===

@comprehensive_bot_bp.route('/bots/status', methods=['GET'])
def get_all_bots_status():
    """Get comprehensive status of all bots"""
    try:
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        status = ecosystem.get_comprehensive_status()
        
        return jsonify({
            'ecosystem_status': status['ecosystem_status'],
            'total_bots': status['total_registered_bots'],
            'active_bots': status['active_bots'],
            'enabled_bots': status['enabled_bots'],
            'system_health': status['system_health'],
            'categories': status['categories'],
            'capabilities': status['capabilities'],
            'top_performers': status.get('top_performing_bots', []),
            'monitoring_active': status.get('monitoring_active', False),
            'emergency_ready': not status.get('emergency_active', False)
        })
        
    except Exception as e:
        logger.error(f"Bot status error: {e}")
        return jsonify({'error': str(e)}), 500

@comprehensive_bot_bp.route('/bots/<bot_id>/start', methods=['POST'])
def start_bot(bot_id):
    """Start a specific bot"""
    try:
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        success = ecosystem.start_bot(bot_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Bot {bot_id} started successfully',
                'bot_id': bot_id
            })
        else:
            return jsonify({
                'success': False,
                'error': f'Failed to start bot {bot_id}',
                'bot_id': bot_id
            }), 400
            
    except Exception as e:
        logger.error(f"Start bot error: {e}")
        return jsonify({'error': str(e)}), 500

@comprehensive_bot_bp.route('/bots/<bot_id>/execute', methods=['POST'])
def execute_bot_command(bot_id):
    """Execute a command on a specific bot"""
    try:
        data = request.json or {}
        command = data.get('command', '')
        payload = data.get('payload', {})
        
        if not command:
            return jsonify({'error': 'No command provided'}), 400
        
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        # Execute command asynchronously
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            result = loop.run_until_complete(
                ecosystem.execute_bot_command(bot_id, command, payload)
            )
            
            return jsonify({
                'success': result.get('success', 'error' not in result),
                'result': result,
                'bot_id': bot_id,
                'command': command
            })
            
        finally:
            loop.close()
            
    except Exception as e:
        logger.error(f"Execute bot command error: {e}")
        return jsonify({'error': str(e)}), 500

# === CAPABILITY-BASED ENDPOINTS ===

@comprehensive_bot_bp.route('/capabilities/<capability>/execute', methods=['POST'])
def execute_by_capability(capability):
    """Execute command using bot with specific capability"""
    try:
        data = request.json or {}
        command = data.get('command', '')
        payload = data.get('payload', {})
        
        if not command:
            return jsonify({'error': 'No command provided'}), 400
        
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        # Convert capability string to enum
        try:
            capability_enum = BotCapability(capability)
        except ValueError:
            return jsonify({
                'error': f'Unknown capability: {capability}',
                'available_capabilities': [cap.value for cap in BotCapability]
            }), 400
        
        result = execute_bot_by_capability(
            ecosystem,
            [capability_enum],
            command,
            payload
        )
        
        return jsonify({
            'success': result.get('success', 'error' not in result),
            'result': result,
            'capability': capability,
            'command': command
        })
        
    except Exception as e:
        logger.error(f"Execute by capability error: {e}")
        return jsonify({'error': str(e)}), 500

@comprehensive_bot_bp.route('/capabilities', methods=['GET'])
def list_capabilities():
    """List all available bot capabilities"""
    try:
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        status = ecosystem.get_comprehensive_status()
        capabilities = status.get('capabilities', {})
        
        capability_list = []
        for cap_name, stats in capabilities.items():
            capability_list.append({
                'name': cap_name,
                'description': cap_name.replace('_', ' ').title(),
                'total_bots': stats['total_bots'],
                'active_bots': stats['active_bots'],
                'available': stats['active_bots'] > 0
            })
        
        return jsonify({
            'capabilities': capability_list,
            'total_capabilities': len(capability_list)
        })
        
    except Exception as e:
        logger.error(f"List capabilities error: {e}")
        return jsonify({'error': str(e)}), 500

# === SPECIALIZED BOT ENDPOINTS ===

@comprehensive_bot_bp.route('/security/check-content', methods=['POST'])
def check_content_safety():
    """Check content safety using security bots"""
    try:
        data = request.json or {}
        content = data.get('content', '')
        context = data.get('context', {})
        
        if not content:
            return jsonify({'error': 'No content provided'}), 400
        
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        result = ecosystem.check_content_safety(content, context)
        
        return jsonify({
            'safe': result.get('safe', True),
            'action': result.get('action', 'allow'),
            'severity': result.get('severity', 0),
            'violations': result.get('violations', []),
            'reason': result.get('reason', 'content_check'),
            'confidence': result.get('confidence', 0.5),
            'message': result.get('message', 'Content safety check completed')
        })
        
    except Exception as e:
        logger.error(f"Content safety check error: {e}")
        return jsonify({'error': str(e)}), 500

@comprehensive_bot_bp.route('/helper/integrate-plugin', methods=['POST'])
def integrate_plugin():
    """Integrate a new plugin using helper bots"""
    try:
        data = request.json or {}
        plugin_type = data.get('plugin_type', '')
        config = data.get('config', {})
        
        if not plugin_type:
            return jsonify({'error': 'No plugin type provided'}), 400
        
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        result = execute_bot_by_capability(
            ecosystem,
            [BotCapability.PLUGIN_INTEGRATION],
            'plugin_integration',
            {'plugin_type': plugin_type, 'config': config}
        )
        
        return jsonify({
            'success': result.get('success', False),
            'plugin_type': plugin_type,
            'integration_steps': result.get('integration_steps', []),
            'message': result.get('message', 'Plugin integration completed'),
            'next_steps': result.get('next_steps', [])
        })
        
    except Exception as e:
        logger.error(f"Plugin integration error: {e}")
        return jsonify({'error': str(e)}), 500

@comprehensive_bot_bp.route('/media/generate-video', methods=['POST'])
def generate_video():
    """Generate video using media bots"""
    try:
        data = request.json or {}
        scenes = data.get('scenes', [])
        voiceover = data.get('voiceover', False)
        
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        result = execute_bot_by_capability(
            ecosystem,
            [BotCapability.VIDEO_GENERATION],
            'generate_video',
            {'scenes': scenes, 'voiceover': voiceover}
        )
        
        return jsonify({
            'success': result.get('success', False),
            'output_path': result.get('output_path', ''),
            'processing_steps': result.get('processing_steps', []),
            'voiceover_enabled': voiceover,
            'scenes_processed': len(scenes),
            'message': result.get('message', 'Video generation completed')
        })
        
    except Exception as e:
        logger.error(f"Video generation error: {e}")
        return jsonify({'error': str(e)}), 500

@comprehensive_bot_bp.route('/legal/generate-document', methods=['POST'])
def generate_legal_document():
    """Generate legal document using legal bots"""
    try:
        data = request.json or {}
        document_type = data.get('document_type', 'policy')
        requirements = data.get('requirements', {})
        
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        result = execute_bot_by_capability(
            ecosystem,
            [BotCapability.DOCUMENT_GENERATION],
            'generate_document',
            {'document_type': document_type, 'requirements': requirements}
        )
        
        return jsonify({
            'success': result.get('success', False),
            'document_type': document_type,
            'output_file': result.get('output_file', ''),
            'generation_steps': result.get('generation_steps', []),
            'compliance_checked': result.get('compliance_checked', False),
            'message': result.get('message', 'Legal document generation completed')
        })
        
    except Exception as e:
        logger.error(f"Legal document generation error: {e}")
        return jsonify({'error': str(e)}), 500

@comprehensive_bot_bp.route('/builder/scaffold-project', methods=['POST'])
def scaffold_project():
    """Scaffold new project using builder bots"""
    try:
        data = request.json or {}
        project_spec = data.get('project', {})
        stack_spec = data.get('stack', {})
        
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        result = execute_bot_by_capability(
            ecosystem,
            [BotCapability.PROJECT_SCAFFOLDING],
            'scaffold_project',
            {'project': project_spec, 'stack': stack_spec}
        )
        
        return jsonify({
            'success': result.get('success', False),
            'project_name': project_spec.get('name', 'new_project'),
            'framework': stack_spec.get('framework', 'flask'),
            'output_zip': result.get('output_zip', ''),
            'generation_steps': result.get('generation_steps', []),
            'message': result.get('message', 'Project scaffolding completed')
        })
        
    except Exception as e:
        logger.error(f"Project scaffolding error: {e}")
        return jsonify({'error': str(e)}), 500

@comprehensive_bot_bp.route('/commerce/create-listing', methods=['POST'])
def create_marketplace_listing():
    """Create marketplace listing using commerce bots"""
    try:
        data = request.json or {}
        listing_data = data.get('listing_data', {})
        
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        result = execute_bot_by_capability(
            ecosystem,
            [BotCapability.MARKETPLACE_INTEGRATION],
            'marketplace_integration',
            {'listing_data': listing_data}
        )
        
        return jsonify({
            'success': result.get('success', False),
            'listing_id': result.get('listing_id', ''),
            'listing_url': result.get('listing_url', ''),
            'keys_generated': result.get('keys_generated', 0),
            'creation_steps': result.get('creation_steps', []),
            'message': result.get('message', 'Marketplace listing created')
        })
        
    except Exception as e:
        logger.error(f"Marketplace listing error: {e}")
        return jsonify({'error': str(e)}), 500

@comprehensive_bot_bp.route('/automation/execute-workflow', methods=['POST'])
def execute_workflow():
    """Execute workflow using automation bots"""
    try:
        data = request.json or {}
        workflow_spec = data.get('workflow', {})
        
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        result = execute_bot_by_capability(
            ecosystem,
            [BotCapability.WORKFLOW_EXECUTION],
            'execute_workflow',
            {'workflow': workflow_spec}
        )
        
        return jsonify({
            'success': result.get('success', False),
            'workflow_executed': True,
            'execution_steps': result.get('execution_steps', []),
            'message': result.get('message', 'Workflow execution completed')
        })
        
    except Exception as e:
        logger.error(f"Workflow execution error: {e}")
        return jsonify({'error': str(e)}), 500

@comprehensive_bot_bp.route('/data/convert', methods=['POST'])
def convert_data():
    """Convert data using data processing bots"""
    try:
        data = request.json or {}
        prompt = data.get('prompt', '')
        tone = data.get('tone', 'professional')
        format_type = data.get('format', 'content')
        
        if not prompt:
            return jsonify({'error': 'No prompt provided'}), 400
        
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        result = execute_bot_by_capability(
            ecosystem,
            [BotCapability.DATA_CONVERSION],
            'convert_data',
            {'prompt': prompt, 'tone': tone, 'format': format_type}
        )
        
        return jsonify({
            'success': result.get('success', False),
            'response': result.get('response', ''),
            'tone': tone,
            'format': format_type,
            'message': result.get('message', 'Data conversion completed')
        })
        
    except Exception as e:
        logger.error(f"Data conversion error: {e}")
        return jsonify({'error': str(e)}), 500

@comprehensive_bot_bp.route('/agent/trigger', methods=['POST'])
def trigger_agent_action():
    """Trigger autonomous agent action"""
    try:
        data = request.json or {}
        command = data.get('command', '')
        
        if not command:
            return jsonify({'error': 'No command provided'}), 400
        
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        result = execute_bot_by_capability(
            ecosystem,
            [BotCapability.AUTONOMOUS_ACTION],
            'autonomous_action',
            {'command': command}
        )
        
        return jsonify({
            'success': result.get('success', False),
            'command': command,
            'status': result.get('status', ''),
            'trigger_file': result.get('trigger_file', ''),
            'message': result.get('message', 'Agent action triggered')
        })
        
    except Exception as e:
        logger.error(f"Agent trigger error: {e}")
        return jsonify({'error': str(e)}), 500

# === MONITORING AND ANALYTICS ===

@comprehensive_bot_bp.route('/monitoring/start', methods=['POST'])
def start_monitoring():
    """Start comprehensive system monitoring"""
    try:
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        ecosystem.start_active_monitoring()
        
        return jsonify({
            'success': True,
            'message': 'Comprehensive monitoring started',
            'monitoring_active': True,
            'security_bots_monitoring': True
        })
        
    except Exception as e:
        logger.error(f"Start monitoring error: {e}")
        return jsonify({'error': str(e)}), 500

@comprehensive_bot_bp.route('/monitoring/stop', methods=['POST'])
def stop_monitoring():
    """Stop comprehensive system monitoring"""
    try:
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        ecosystem.stop_monitoring()
        
        return jsonify({
            'success': True,
            'message': 'Comprehensive monitoring stopped',
            'monitoring_active': False
        })
        
    except Exception as e:
        logger.error(f"Stop monitoring error: {e}")
        return jsonify({'error': str(e)}), 500

@comprehensive_bot_bp.route('/analytics/usage', methods=['GET'])
def get_bot_usage_analytics():
    """Get bot usage analytics"""
    try:
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        status = ecosystem.get_comprehensive_status()
        
        return jsonify({
            'usage_stats': status.get('usage_stats', {}),
            'top_performers': status.get('top_performing_bots', []),
            'category_performance': status.get('categories', {}),
            'capability_utilization': status.get('capabilities', {}),
            'system_health': status.get('system_health', 'unknown')
        })
        
    except Exception as e:
        logger.error(f"Usage analytics error: {e}")
        return jsonify({'error': str(e)}), 500

# === SYSTEM MANAGEMENT ===

@comprehensive_bot_bp.route('/system/shutdown', methods=['POST'])
def shutdown_all_bots():
    """Gracefully shutdown all bots"""
    try:
        ecosystem = get_bot_ecosystem()
        if not ecosystem:
            return jsonify({'error': 'Bot ecosystem not available'}), 503
        
        ecosystem.shutdown_all_bots()
        
        # Clear global instance
        global _bot_ecosystem
        _bot_ecosystem = None
        
        return jsonify({
            'success': True,
            'message': 'All bots shutdown successfully',
            'ecosystem_status': 'shutdown'
        })
        
    except Exception as e:
        logger.error(f"Shutdown error: {e}")
        return jsonify({'error': str(e)}), 500

@comprehensive_bot_bp.route('/system/restart', methods=['POST'])
def restart_ecosystem():
    """Restart the entire bot ecosystem"""
    try:
        # Shutdown existing ecosystem
        ecosystem = get_bot_ecosystem()
        if ecosystem:
            ecosystem.shutdown_all_bots()
        
        # Clear and recreate
        global _bot_ecosystem
        _bot_ecosystem = None
        
        new_ecosystem = get_bot_ecosystem()
        if not new_ecosystem:
            return jsonify({'error': 'Failed to restart bot ecosystem'}), 503
        
        status = new_ecosystem.get_comprehensive_status()
        
        return jsonify({
            'success': True,
            'message': 'Bot ecosystem restarted successfully',
            'ecosystem_status': status['ecosystem_status'],
            'active_bots': status['active_bots'],
            'total_bots': status['total_registered_bots']
        })
        
    except Exception as e:
        logger.error(f"Restart error: {e}")
        return jsonify({'error': str(e)}), 500

# === HEALTH CHECK ===

@comprehensive_bot_bp.route('/health', methods=['GET'])
def health_check():
    """Comprehensive health check for all bot systems"""
    try:
        ecosystem = get_bot_ecosystem()
        
        if not ecosystem:
            return jsonify({
                'status': 'unhealthy',
                'ecosystem_available': False,
                'message': 'Bot ecosystem not available'
            }), 503
        
        status = ecosystem.get_comprehensive_status()
        
        health_status = {
            'status': 'healthy' if status['ecosystem_status'] == 'operational' else 'degraded',
            'ecosystem_available': True,
            'total_bots': status['total_registered_bots'],
            'active_bots': status['active_bots'],
            'system_health': status['system_health'],
            'emergency_ready': not status.get('emergency_active', False),
            'monitoring_active': status.get('monitoring_active', False),
            'categories_status': {
                category: f"{stats['active']}/{stats['total']} active"
                for category, stats in status['categories'].items()
            },
            'timestamp': datetime.utcnow().isoformat()
        }
        
        return jsonify(health_status)
        
    except Exception as e:
        logger.error(f"Health check error: {e}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

# Export blueprint
__all__ = ['comprehensive_bot_bp']
