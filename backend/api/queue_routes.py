#!/usr/bin/env python3
"""
CAT CHAT Async Task Queue API Routes
Purpose: REST API endpoints for task queue management
Integration: Priority 2.4 - Async Processing System
"""

from flask import Blueprint, request, jsonify, current_app
import logging
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)

# Create blueprint
queue_bp = Blueprint('queue_bp', __name__, url_prefix='/api/queue')

@queue_bp.route('/health', methods=['GET'])
def queue_health():
    """Get task queue health status"""
    try:
        from async_task_queue import get_task_queue
        queue = get_task_queue()
        stats = queue.get_queue_stats()
        
        return jsonify({
            'status': 'healthy' if stats['queue_running'] else 'stopped',
            'queue_stats': stats,
            'features': {
                'async_processing': True,
                'scheduled_tasks': True,
                'priority_queue': True,
                'bulk_operations': True,
                'retry_logic': True
            },
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Queue health check failed: {e}")
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@queue_bp.route('/submit', methods=['POST'])
def submit_task():
    """Submit a new task to the queue"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data or 'task_type' not in data:
            return jsonify({
                'error': 'Missing required field: task_type'
            }), 400
        
        task_type = data['task_type']
        payload = data.get('payload', {})
        priority = data.get('priority', 'normal')
        user_id = data.get('user_id', 'default')
        schedule_at = data.get('schedule_at')  # ISO format string
        max_retries = data.get('max_retries', 3)
        timeout_seconds = data.get('timeout_seconds', 300)
        
        # Parse schedule_at if provided
        schedule_datetime = None
        if schedule_at:
            try:
                schedule_datetime = datetime.fromisoformat(schedule_at.replace('Z', '+00:00'))
            except ValueError:
                return jsonify({
                    'error': 'Invalid schedule_at format. Use ISO format.'
                }), 400
        
        # Submit task
        from async_task_queue import get_task_queue, TaskPriority
        queue = get_task_queue()
        
        # Convert priority string to enum
        priority_map = {
            'critical': TaskPriority.CRITICAL,
            'high': TaskPriority.HIGH,
            'normal': TaskPriority.NORMAL,
            'low': TaskPriority.LOW,
            'bulk': TaskPriority.BULK
        }
        
        priority_enum = priority_map.get(priority.lower(), TaskPriority.NORMAL)
        
        task_id = queue.submit_task(
            task_type=task_type,
            payload=payload,
            priority=priority_enum,
            schedule_at=schedule_datetime,
            user_id=user_id,
            max_retries=max_retries,
            timeout_seconds=timeout_seconds
        )
        
        return jsonify({
            'status': 'submitted',
            'task_id': task_id,
            'task_type': task_type,
            'priority': priority,
            'scheduled': bool(schedule_datetime),
            'schedule_at': schedule_at if schedule_datetime else None
        })
        
    except Exception as e:
        logger.error(f"Task submission failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@queue_bp.route('/status/<task_id>', methods=['GET'])
def get_task_status(task_id: str):
    """Get status of a specific task"""
    try:
        from async_task_queue import get_task_queue
        queue = get_task_queue()
        
        task_result = queue.get_task_status(task_id)
        
        if not task_result:
            return jsonify({
                'error': 'Task not found'
            }), 404
        
        return jsonify({
            'task_id': task_result.task_id,
            'status': task_result.status.value,
            'result': task_result.result,
            'error': task_result.error,
            'started_at': task_result.started_at,
            'completed_at': task_result.completed_at,
            'execution_time': task_result.execution_time,
            'retry_count': task_result.retry_count
        })
        
    except Exception as e:
        logger.error(f"Task status check failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@queue_bp.route('/cancel/<task_id>', methods=['POST'])
def cancel_task(task_id: str):
    """Cancel a pending task"""
    try:
        from async_task_queue import get_task_queue
        queue = get_task_queue()
        
        success = queue.cancel_task(task_id)
        
        return jsonify({
            'status': 'cancelled' if success else 'failed',
            'task_id': task_id,
            'success': success
        })
        
    except Exception as e:
        logger.error(f"Task cancellation failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@queue_bp.route('/stats', methods=['GET'])
def get_queue_stats():
    """Get comprehensive queue statistics"""
    try:
        from async_task_queue import get_task_queue
        queue = get_task_queue()
        
        stats = queue.get_queue_stats()
        
        return jsonify({
            'queue_statistics': stats,
            'performance_metrics': {
                'throughput': stats['total_processed'],
                'error_rate': stats['total_failed'] / max(stats['total_processed'], 1),
                'average_execution_time': stats['average_execution_time'],
                'queue_efficiency': stats['total_processed'] / max(stats['total_processed'] + stats['total_failed'], 1)
            },
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Queue stats failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@queue_bp.route('/bulk', methods=['POST'])
def submit_bulk_tasks():
    """Submit multiple tasks at once"""
    try:
        data = request.get_json()
        
        if not data or 'tasks' not in data:
            return jsonify({
                'error': 'Missing required field: tasks'
            }), 400
        
        tasks = data['tasks']
        if not isinstance(tasks, list):
            return jsonify({
                'error': 'tasks must be a list'
            }), 400
        
        from async_task_queue import get_task_queue, TaskPriority
        queue = get_task_queue()
        
        priority_map = {
            'critical': TaskPriority.CRITICAL,
            'high': TaskPriority.HIGH,
            'normal': TaskPriority.NORMAL,
            'low': TaskPriority.LOW,
            'bulk': TaskPriority.BULK
        }
        
        submitted_tasks = []
        errors = []
        
        for i, task_data in enumerate(tasks):
            try:
                if 'task_type' not in task_data:
                    errors.append(f"Task {i}: Missing task_type")
                    continue
                
                task_type = task_data['task_type']
                payload = task_data.get('payload', {})
                priority = task_data.get('priority', 'bulk')
                user_id = task_data.get('user_id', 'default')
                
                priority_enum = priority_map.get(priority.lower(), TaskPriority.BULK)
                
                task_id = queue.submit_task(
                    task_type=task_type,
                    payload=payload,
                    priority=priority_enum,
                    user_id=user_id
                )
                
                submitted_tasks.append({
                    'task_id': task_id,
                    'task_type': task_type,
                    'priority': priority
                })
                
            except Exception as e:
                errors.append(f"Task {i}: {str(e)}")
        
        return jsonify({
            'status': 'bulk_submitted',
            'submitted_count': len(submitted_tasks),
            'error_count': len(errors),
            'submitted_tasks': submitted_tasks,
            'errors': errors
        })
        
    except Exception as e:
        logger.error(f"Bulk task submission failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@queue_bp.route('/memory/consolidate', methods=['POST'])
def queue_memory_consolidation():
    """Queue memory consolidation task"""
    try:
        data = request.get_json() or {}
        user_id = data.get('user_id', 'default')
        priority = data.get('priority', 'normal')
        
        from async_task_queue import submit_async_task
        
        task_id = submit_async_task(
            task_type='memory_consolidation',
            payload={'user_id': user_id},
            priority=priority,
            user_id=user_id
        )
        
        return jsonify({
            'status': 'queued',
            'task_id': task_id,
            'task_type': 'memory_consolidation',
            'message': 'Memory consolidation queued for background processing'
        })
        
    except Exception as e:
        logger.error(f"Memory consolidation queue failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@queue_bp.route('/backup/create', methods=['POST'])
def queue_backup_creation():
    """Queue backup creation task"""
    try:
        data = request.get_json() or {}
        user_id = data.get('user_id', 'default')
        backup_path = data.get('backup_path')
        password = data.get('password')
        priority = data.get('priority', 'normal')
        
        from async_task_queue import submit_async_task
        
        task_id = submit_async_task(
            task_type='backup_creation',
            payload={
                'user_id': user_id,
                'backup_path': backup_path,
                'password': password
            },
            priority=priority,
            user_id=user_id
        )
        
        return jsonify({
            'status': 'queued',
            'task_id': task_id,
            'task_type': 'backup_creation',
            'message': 'Backup creation queued for background processing'
        })
        
    except Exception as e:
        logger.error(f"Backup creation queue failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@queue_bp.route('/plugin/execute', methods=['POST'])
def queue_plugin_execution():
    """Queue plugin execution task"""
    try:
        data = request.get_json() or {}
        plugin_id = data.get('plugin_id')
        plugin_payload = data.get('plugin_payload', {})
        priority = data.get('priority', 'high')
        user_id = data.get('user_id', 'default')
        
        if not plugin_id:
            return jsonify({
                'error': 'Missing required field: plugin_id'
            }), 400
        
        from async_task_queue import submit_async_task
        
        task_id = submit_async_task(
            task_type='plugin_execution',
            payload={
                'plugin_id': plugin_id,
                'plugin_payload': plugin_payload
            },
            priority=priority,
            user_id=user_id
        )
        
        return jsonify({
            'status': 'queued',
            'task_id': task_id,
            'task_type': 'plugin_execution',
            'plugin_id': plugin_id,
            'message': 'Plugin execution queued for background processing'
        })
        
    except Exception as e:
        logger.error(f"Plugin execution queue failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@queue_bp.route('/handlers', methods=['GET'])
def get_available_handlers():
    """Get list of available task handlers"""
    try:
        from async_task_queue import get_task_queue
        queue = get_task_queue()
        
        handlers = list(queue.task_handlers.keys())
        
        return jsonify({
            'available_handlers': handlers,
            'handler_descriptions': {
                'memory_consolidation': 'Consolidate and optimize memory storage',
                'plugin_execution': 'Execute plugins asynchronously',
                'bulk_memory_processing': 'Process multiple memory entries',
                'theme_generation': 'Generate custom themes',
                'backup_creation': 'Create encrypted backups'
            },
            'total_handlers': len(handlers)
        })
        
    except Exception as e:
        logger.error(f"Handler list failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

# Register error handlers
@queue_bp.errorhandler(404)
def queue_not_found(error):
    return jsonify({
        'error': 'Queue endpoint not found',
        'available_endpoints': [
            '/api/queue/health',
            '/api/queue/submit',
            '/api/queue/status/<task_id>',
            '/api/queue/cancel/<task_id>',
            '/api/queue/stats',
            '/api/queue/bulk',
            '/api/queue/memory/consolidate',
            '/api/queue/backup/create',
            '/api/queue/plugin/execute',
            '/api/queue/handlers'
        ]
    }), 404

@queue_bp.errorhandler(500)
def queue_internal_error(error):
    logger.error(f"Queue API internal error: {error}")
    return jsonify({
        'error': 'Internal queue error',
        'message': 'Check server logs for details'
    }), 500
