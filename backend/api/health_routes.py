#!/usr/bin/env python3
"""
CAT CHAT v3.0 - Health API Routes
Purpose: System health monitoring and status endpoints
"""

from flask import Blueprint, jsonify, current_app
import logging
import os

logger = logging.getLogger(__name__)

health_bp = Blueprint('health', __name__)

@health_bp.route('/health', methods=['GET'])
def health_check():
    """Basic health check endpoint"""
    try:
        # Check basic system health
        health_status = {
            'status': 'healthy',
            'version': '3.0',
            'timestamp': None
        }
        
        # Try to get timestamp
        try:
            from datetime import datetime
            health_status['timestamp'] = datetime.now().isoformat()
        except:
            health_status['timestamp'] = 'unknown'
        
        # Check AI service
        try:
            ai_service = current_app.config.get('AI_SERVICE')
            if ai_service:
                ai_status = ai_service.get_status()
                health_status['ai_service'] = ai_status.get('available', False)
            else:
                health_status['ai_service'] = False
        except Exception as e:
            health_status['ai_service'] = False
            logger.warning(f"AI service check failed: {e}")
        
        # Check memory service
        try:
            memory_service = current_app.config.get('MEMORY_SERVICE')
            if memory_service:
                memory_status = memory_service.get_status()
                health_status['memory_service'] = memory_status.get('available', False)
            else:
                health_status['memory_service'] = False
        except Exception as e:
            health_status['memory_service'] = False
            logger.warning(f"Memory service check failed: {e}")
        
        return jsonify(health_status)
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            'status': 'error',
            'error': str(e),
            'version': '3.0'
        }), 500

@health_bp.route('/health/enhanced', methods=['GET'])
def enhanced_health_check():
    """Enhanced health check with detailed service status"""
    try:
        health_data = {
            'status': 'healthy',
            'enhanced_memory': {
                'overall_status': 'active',
                'subsystems': {
                    'vector_memory': False,
                    'consolidator': False,
                    'context_predictor': False,
                    'quality_controller': False,
                    'background_processor': False
                }
            },
            'features_available': {
                'enhanced_memory': False,
                'vector_search': False,
                'memory_consolidation': False,
                'context_prediction': False,
                'quality_control': False,
                'background_processing': False
            }
        }
        
        # Check enhanced memory manager
        try:
            enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
            if enhanced_memory:
                health_data['enhanced_memory']['overall_status'] = 'active'
                health_data['features_available']['enhanced_memory'] = True
                
                # Check individual subsystems
                subsystems = health_data['enhanced_memory']['subsystems']
                features = health_data['features_available']
                
                # Try to get status from enhanced memory
                try:
                    em_status = enhanced_memory.get_comprehensive_stats()
                    if em_status:
                        subsystems['vector_memory'] = True
                        subsystems['consolidator'] = True
                        features['vector_search'] = True
                        features['memory_consolidation'] = True
                except:
                    pass
                    
        except Exception as e:
            logger.warning(f"Enhanced memory check failed: {e}")
        
        # Add timestamp
        try:
            from datetime import datetime
            health_data['timestamp'] = datetime.now().isoformat()
        except:
            health_data['timestamp'] = 'unknown'
        
        return jsonify(health_data)
        
    except Exception as e:
        logger.error(f"Enhanced health check failed: {e}")
        return jsonify({
            'status': 'error',
            'error': str(e),
            'enhanced_memory': {
                'overall_status': 'error'
            }
        }), 500

@health_bp.route('/status', methods=['GET'])
def detailed_status():
    """Detailed system status endpoint"""
    try:
        status_data = {
            'api_status': 'active',
            'services': {},
            'features': {},
            'environment': {}
        }
        
        # Check services
        services = status_data['services']
        
        # AI Service
        try:
            ai_service = current_app.config.get('AI_SERVICE')
            if ai_service:
                ai_status = ai_service.get_status()
                services['ai_service'] = ai_status.get('available', False)
                services['openai_available'] = ai_status.get('openai_available', False)
                services['claude_available'] = ai_status.get('claude_available', False)
            else:
                services['ai_service'] = False
                services['openai_available'] = False
                services['claude_available'] = False
        except Exception as e:
            services['ai_service'] = False
            logger.warning(f"AI service status check failed: {e}")
        
        # Memory Service
        try:
            memory_service = current_app.config.get('MEMORY_SERVICE')
            if memory_service:
                memory_status = memory_service.get_status()
                services['memory_service'] = memory_status.get('available', False)
                services['enhanced_memory'] = memory_status.get('enhanced_available', False)
            else:
                services['memory_service'] = False
                services['enhanced_memory'] = False
        except Exception as e:
            services['memory_service'] = False
            logger.warning(f"Memory service status check failed: {e}")
        
        # Features
        features = status_data['features']
        features['chat'] = services.get('ai_service', False)
        features['memory'] = services.get('memory_service', False)
        features['themes'] = True  # Always available
        features['personas'] = True  # Always available
        
        # Environment
        env = status_data['environment']
        env['python_version'] = f"{os.sys.version_info.major}.{os.sys.version_info.minor}.{os.sys.version_info.micro}"
        env['has_openai_key'] = bool(os.getenv('OPENAI_API_KEY'))
        env['has_claude_key'] = bool(os.getenv('CLAUDE_API_KEY'))
        env['debug_mode'] = current_app.debug
        
        return jsonify(status_data)
        
    except Exception as e:
        logger.error(f"Status check failed: {e}")
        return jsonify({
            'api_status': 'error',
            'error': str(e)
        }), 500

if __name__ == "__main__":
    print("Health routes module loaded")
