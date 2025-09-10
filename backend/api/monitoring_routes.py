#!/usr/bin/env python3
"""
CAT CHAT Resource Monitoring API Routes
Purpose: REST API endpoints for system monitoring and performance
Integration: Priority 2.6 - Resource Management System
"""

from flask import Blueprint, request, jsonify, current_app
import logging
from datetime import datetime
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

# Create blueprint
monitoring_bp = Blueprint('monitoring_bp', __name__, url_prefix='/api/monitoring')

@monitoring_bp.route('/health', methods=['GET'])
def monitoring_health():
    """Get monitoring system health status"""
    try:
        from resource_monitor import get_resource_monitor
        monitor = get_resource_monitor()
        
        summary = monitor.get_performance_summary()
        current_metrics = monitor.get_current_metrics()
        
        return jsonify({
            'monitoring_status': 'active' if monitor.monitoring_active else 'inactive',
            'system_health': summary,
            'current_metrics': summary.get('current_metrics', {}),
            'features': {
                'resource_monitoring': True,
                'performance_alerts': True,
                'auto_optimization': monitor.optimization_enabled,
                'metrics_history': True,
                'disk_cleanup': monitor.auto_cleanup_enabled
            },
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Monitoring health check failed: {e}")
        return jsonify({
            'monitoring_status': 'error',
            'error': str(e)
        }), 500

@monitoring_bp.route('/metrics/current', methods=['GET'])
def get_current_metrics():
    """Get current system metrics"""
    try:
        from resource_monitor import get_resource_monitor
        monitor = get_resource_monitor()
        
        current_metrics = monitor.get_current_metrics()
        if not current_metrics:
            return jsonify({
                'error': 'No metrics available'
            }), 404
        
        # Convert dataclass to dict
        from dataclasses import asdict
        metrics_dict = asdict(current_metrics)
        
        return jsonify({
            'status': 'success',
            'metrics': metrics_dict,
            'timestamp': current_metrics.timestamp
        })
        
    except Exception as e:
        logger.error(f"Current metrics retrieval failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@monitoring_bp.route('/metrics/history', methods=['GET'])
def get_metrics_history():
    """Get historical metrics"""
    try:
        # Get query parameters
        hours = request.args.get('hours', default=24, type=int)
        limit = request.args.get('limit', default=100, type=int)
        
        if hours > 168:  # Limit to 1 week
            hours = 168
        if limit > 1000:  # Limit to 1000 entries
            limit = 1000
        
        from resource_monitor import get_resource_monitor
        monitor = get_resource_monitor()
        
        metrics_history = monitor.get_metrics_history(hours=hours)
        
        # Limit results
        if len(metrics_history) > limit:
            # Take evenly spaced samples
            step = len(metrics_history) // limit
            metrics_history = metrics_history[::step][:limit]
        
        # Convert to dict format
        from dataclasses import asdict
        history_data = [asdict(metrics) for metrics in metrics_history]
        
        return jsonify({
            'status': 'success',
            'period_hours': hours,
            'total_entries': len(history_data),
            'metrics_history': history_data
        })
        
    except Exception as e:
        logger.error(f"Metrics history retrieval failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@monitoring_bp.route('/alerts', methods=['GET'])
def get_alerts():
    """Get current alerts"""
    try:
        from resource_monitor import get_resource_monitor
        monitor = get_resource_monitor()
        
        # Get alert parameters
        include_resolved = request.args.get('include_resolved', default=False, type=bool)
        
        if include_resolved:
            alerts = monitor.alerts
        else:
            alerts = monitor.get_active_alerts()
        
        # Convert to dict format
        from dataclasses import asdict
        alerts_data = [asdict(alert) for alert in alerts]
        
        return jsonify({
            'status': 'success',
            'total_alerts': len(alerts_data),
            'active_alerts': len(monitor.get_active_alerts()),
            'alerts': alerts_data
        })
        
    except Exception as e:
        logger.error(f"Alerts retrieval failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@monitoring_bp.route('/performance', methods=['GET'])
def get_performance_summary():
    """Get comprehensive performance summary"""
    try:
        from resource_monitor import get_resource_monitor
        monitor = get_resource_monitor()
        
        summary = monitor.get_performance_summary()
        
        return jsonify({
            'status': 'success',
            'performance_summary': summary,
            'recommendations': _generate_recommendations(summary)
        })
        
    except Exception as e:
        logger.error(f"Performance summary failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@monitoring_bp.route('/optimize', methods=['POST'])
def trigger_optimization():
    """Manually trigger performance optimization"""
    try:
        from resource_monitor import trigger_manual_optimization
        
        result = trigger_manual_optimization()
        
        if result['status'] == 'success':
            return jsonify({
                'status': 'optimization_triggered',
                'message': 'Manual optimization completed',
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify(result), 400
            
    except Exception as e:
        logger.error(f"Manual optimization failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@monitoring_bp.route('/thresholds', methods=['GET', 'POST'])
def manage_thresholds():
    """Get or update alert thresholds"""
    try:
        from resource_monitor import get_resource_monitor, set_alert_threshold
        monitor = get_resource_monitor()
        
        if request.method == 'GET':
            return jsonify({
                'status': 'success',
                'thresholds': monitor.alert_thresholds
            })
        
        elif request.method == 'POST':
            data = request.get_json()
            if not data:
                return jsonify({
                    'error': 'No data provided'
                }), 400
            
            updated_thresholds = {}
            errors = []
            
            for metric_name, threshold in data.items():
                if isinstance(threshold, (int, float)) and threshold > 0:
                    if set_alert_threshold(metric_name, float(threshold)):
                        updated_thresholds[metric_name] = threshold
                    else:
                        errors.append(f"Unknown metric: {metric_name}")
                else:
                    errors.append(f"Invalid threshold for {metric_name}: {threshold}")
            
            return jsonify({
                'status': 'thresholds_updated',
                'updated_thresholds': updated_thresholds,
                'errors': errors,
                'current_thresholds': monitor.alert_thresholds
            })
            
    except Exception as e:
        logger.error(f"Threshold management failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@monitoring_bp.route('/cleanup', methods=['POST'])
def trigger_cleanup():
    """Manually trigger system cleanup"""
    try:
        from resource_monitor import get_resource_monitor
        monitor = get_resource_monitor()
        
        # Get cleanup options
        data = request.get_json() or {}
        cleanup_type = data.get('type', 'standard')  # 'standard' or 'emergency'
        
        current_metrics = monitor.get_current_metrics()
        if not current_metrics:
            return jsonify({
                'error': 'No current metrics available'
            }), 400
        
        if cleanup_type == 'emergency':
            monitor._emergency_optimization(current_metrics)
            message = 'Emergency cleanup and optimization completed'
        else:
            monitor._auto_optimize(current_metrics)
            message = 'Standard cleanup and optimization completed'
        
        return jsonify({
            'status': 'cleanup_completed',
            'cleanup_type': cleanup_type,
            'message': message,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Manual cleanup failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@monitoring_bp.route('/export', methods=['POST'])
def export_metrics():
    """Export metrics to file"""
    try:
        data = request.get_json() or {}
        hours = data.get('hours', 24)
        filename = data.get('filename', f'metrics_export_{int(datetime.now().timestamp())}.json')
        
        # Ensure filename is safe
        filename = filename.replace('/', '_').replace('\\', '_')
        if not filename.endswith('.json'):
            filename += '.json'
        
        from resource_monitor import get_resource_monitor
        monitor = get_resource_monitor()
        
        export_path = f"exports/{filename}"
        
        # Create exports directory
        from pathlib import Path
        Path("exports").mkdir(exist_ok=True)
        
        success = monitor.export_metrics(export_path, hours=hours)
        
        if success:
            return jsonify({
                'status': 'export_completed',
                'filename': export_path,
                'period_hours': hours,
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify({
                'error': 'Export failed'
            }), 500
            
    except Exception as e:
        logger.error(f"Metrics export failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@monitoring_bp.route('/settings', methods=['GET', 'POST'])
def manage_settings():
    """Get or update monitoring settings"""
    try:
        from resource_monitor import get_resource_monitor
        monitor = get_resource_monitor()
        
        if request.method == 'GET':
            return jsonify({
                'status': 'success',
                'settings': {
                    'monitoring_active': monitor.monitoring_active,
                    'monitoring_interval': monitor.monitoring_interval,
                    'optimization_enabled': monitor.optimization_enabled,
                    'auto_cleanup_enabled': monitor.auto_cleanup_enabled,
                    'history_size': monitor.history_size
                }
            })
        
        elif request.method == 'POST':
            data = request.get_json() or {}
            updated_settings = {}
            
            # Update optimization settings
            if 'optimization_enabled' in data:
                monitor.optimization_enabled = bool(data['optimization_enabled'])
                updated_settings['optimization_enabled'] = monitor.optimization_enabled
            
            if 'auto_cleanup_enabled' in data:
                monitor.auto_cleanup_enabled = bool(data['auto_cleanup_enabled'])
                updated_settings['auto_cleanup_enabled'] = monitor.auto_cleanup_enabled
            
            return jsonify({
                'status': 'settings_updated',
                'updated_settings': updated_settings,
                'current_settings': {
                    'monitoring_active': monitor.monitoring_active,
                    'optimization_enabled': monitor.optimization_enabled,
                    'auto_cleanup_enabled': monitor.auto_cleanup_enabled
                }
            })
            
    except Exception as e:
        logger.error(f"Settings management failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

def _generate_recommendations(summary: Dict) -> List[str]:
    """Generate performance recommendations based on summary"""
    recommendations = []
    
    current_metrics = summary.get('current_metrics', {})
    health_score = summary.get('health_score', 100)
    
    # CPU recommendations
    cpu_percent = current_metrics.get('cpu_percent', 0)
    if cpu_percent > 80:
        recommendations.append("High CPU usage detected. Consider reducing concurrent tasks or upgrading hardware.")
    elif cpu_percent < 20:
        recommendations.append("Low CPU usage. You could increase worker threads for better performance.")
    
    # Memory recommendations
    memory_percent = current_metrics.get('memory_percent', 0)
    if memory_percent > 85:
        recommendations.append("High memory usage. Enable automatic cache clearing or add more RAM.")
    elif memory_percent > 70:
        recommendations.append("Moderate memory usage. Monitor for memory leaks and consider periodic restarts.")
    
    # Disk recommendations
    disk_percent = current_metrics.get('disk_usage_percent', 0)
    if disk_percent > 90:
        recommendations.append("Critical disk space. Enable automatic cleanup and consider storage expansion.")
    elif disk_percent > 80:
        recommendations.append("High disk usage. Schedule regular cleanup tasks.")
    
    # Queue recommendations
    queue_size = current_metrics.get('queue_size', 0)
    if queue_size > 100:
        recommendations.append("Large task queue detected. Consider increasing worker threads.")
    elif queue_size == 0:
        recommendations.append("Queue is empty. System is running efficiently.")
    
    # Response time recommendations
    response_time = current_metrics.get('response_time_avg', 0)
    if response_time > 5.0:
        recommendations.append("Slow response times. Check database performance and enable caching.")
    elif response_time < 1.0:
        recommendations.append("Excellent response times. Current configuration is optimal.")
    
    # Error rate recommendations
    error_rate = current_metrics.get('error_rate', 0)
    if error_rate > 0.1:
        recommendations.append("High error rate detected. Check logs for recurring issues.")
    elif error_rate == 0:
        recommendations.append("No errors detected. System is stable.")
    
    # Overall health recommendations
    if health_score < 60:
        recommendations.append("Poor system health. Consider immediate optimization and resource scaling.")
    elif health_score < 80:
        recommendations.append("Fair system health. Monitor closely and optimize proactively.")
    elif health_score > 95:
        recommendations.append("Excellent system health. Current configuration is optimal.")
    
    return recommendations

# Register error handlers
@monitoring_bp.errorhandler(404)
def monitoring_not_found(error):
    return jsonify({
        'error': 'Monitoring endpoint not found',
        'available_endpoints': [
            '/api/monitoring/health',
            '/api/monitoring/metrics/current',
            '/api/monitoring/metrics/history',
            '/api/monitoring/alerts',
            '/api/monitoring/performance',
            '/api/monitoring/optimize',
            '/api/monitoring/thresholds',
            '/api/monitoring/cleanup',
            '/api/monitoring/export',
            '/api/monitoring/settings'
        ]
    }), 404

@monitoring_bp.errorhandler(500)
def monitoring_internal_error(error):
    logger.error(f"Monitoring API internal error: {error}")
    return jsonify({
        'error': 'Internal monitoring error',
        'message': 'Check server logs for details'
    }), 500
