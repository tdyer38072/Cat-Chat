#!/usr/bin/env python3
"""
AI Agent Framework API Routes
RESTful API for managing AI agents and tasks
Location: backend/api/agent_routes.py
"""

from flask import Blueprint, request, jsonify, current_app
import logging
from datetime import datetime
import asyncio
from typing import Dict, List, Any

# Import AI Agent Framework
from ai_agents.agent_framework import (
    agent_framework,
    AgentType,
    AgentCapability,
    AgentPriority,
    AgentStatus,
    create_customer_support_task,
    create_security_scan_task,
    create_system_repair_task
)

logger = logging.getLogger(__name__)

# Create AI Agent Blueprint
agent_bp = Blueprint('ai_agents', __name__, url_prefix='/api/agents')

# === AGENT FRAMEWORK STATUS ===

@agent_bp.route('/health', methods=['GET'])
def agent_health():
    """AI Agent Framework health check"""
    try:
        status = agent_framework.get_framework_status()
        
        return jsonify({
            "status": "healthy",
            "ai_agent_framework": {
                "operational": True,
                "core_agents_active": True,
                "task_processing": True,
                "autonomous_operation": True
            },
            "framework_status": status,
            "available_agent_types": [agent_type.value for agent_type in AgentType],
            "available_capabilities": [cap.value for cap in AgentCapability],
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Agent framework health check failed: {e}")
        return jsonify({"status": "error", "error": str(e)}), 500

@agent_bp.route('/status', methods=['GET'])
def get_framework_status():
    """Get detailed framework status"""
    try:
        status = agent_framework.get_framework_status()
        
        return jsonify({
            "success": True,
            "framework_status": status,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to get framework status: {e}")
        return jsonify({"error": str(e)}), 500

# === AGENT MANAGEMENT ===

@agent_bp.route('/list', methods=['GET'])
def list_agents():
    """List all registered agents"""
    try:
        agents_list = []
        
        for agent_id, agent in agent_framework.agents.items():
            agent_info = agent.get_status()
            agents_list.append(agent_info)
        
        return jsonify({
            "success": True,
            "agents": agents_list,
            "total_agents": len(agents_list),
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to list agents: {e}")
        return jsonify({"error": str(e)}), 500

@agent_bp.route('/<agent_id>', methods=['GET'])
def get_agent_details(agent_id):
    """Get detailed information about a specific agent"""
    try:
        if agent_id not in agent_framework.agents:
            return jsonify({"error": "Agent not found"}), 404
        
        agent = agent_framework.agents[agent_id]
        agent_details = agent.get_status()
        
        # Add additional details
        agent_details.update({
            "config": agent.config,
            "learning_data_count": len(agent.learning_data),
            "memory_items": len(agent.memory),
            "framework_integration": True
        })
        
        return jsonify({
            "success": True,
            "agent": agent_details,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to get agent details for {agent_id}: {e}")
        return jsonify({"error": str(e)}), 500

@agent_bp.route('/<agent_id>/performance', methods=['GET'])
def get_agent_performance(agent_id):
    """Get agent performance metrics"""
    try:
        if agent_id not in agent_framework.agents:
            return jsonify({"error": "Agent not found"}), 404
        
        agent = agent_framework.agents[agent_id]
        
        performance_data = {
            "agent_id": agent_id,
            "agent_name": agent.metadata.name,
            "performance_metrics": agent.performance_metrics,
            "metadata": {
                "tasks_completed": agent.metadata.tasks_completed,
                "success_rate": agent.metadata.success_rate,
                "last_active": agent.metadata.last_active.isoformat() if agent.metadata.last_active else None,
                "specialization": agent.metadata.specialization
            },
            "learning_insights": len(agent.learning_data),
            "status": agent.status.value
        }
        
        return jsonify({
            "success": True,
            "performance": performance_data,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to get agent performance for {agent_id}: {e}")
        return jsonify({"error": str(e)}), 500

# === TASK MANAGEMENT ===

@agent_bp.route('/tasks/assign', methods=['POST'])
def assign_task():
    """Assign a task to an appropriate agent"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['agent_type', 'task_type', 'description', 'payload']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Create task based on type
        agent_type_str = data['agent_type']
        task_type = data['task_type']
        description = data['description']
        payload = data['payload']
        priority_str = data.get('priority', 'MEDIUM')
        
        # Convert string to enum
        try:
            agent_type = AgentType(agent_type_str)
            priority = AgentPriority[priority_str]
        except (ValueError, KeyError):
            return jsonify({"error": "Invalid agent_type or priority"}), 400
        
        # Create task
        task_id = f"{task_type}_{int(datetime.now().timestamp() * 1000)}"
        
        from ai_agents.agent_framework import AgentTask
        task = AgentTask(
            id=task_id,
            agent_type=agent_type,
            task_type=task_type,
            description=description,
            priority=priority,
            payload=payload,
            created_at=datetime.now()
        )
        
        # Assign task to framework
        success = agent_framework.assign_task(task)
        
        if success:
            return jsonify({
                "success": True,
                "task_id": task_id,
                "message": "Task assigned successfully",
                "estimated_completion": "1-5 minutes",
                "timestamp": datetime.now().isoformat()
            })
        else:
            return jsonify({"error": "Failed to assign task"}), 500
            
    except Exception as e:
        logger.error(f"Failed to assign task: {e}")
        return jsonify({"error": str(e)}), 500

@agent_bp.route('/tasks/active', methods=['GET'])
def get_active_tasks():
    """Get all currently active tasks"""
    try:
        active_tasks_info = []
        
        for task_id, task_info in agent_framework.active_tasks.items():
            task_details = {
                "task_id": task_id,
                "agent_id": task_info["agent"],
                "description": task_info["task"].description,
                "task_type": task_info["task"].task_type,
                "priority": task_info["task"].priority.value,
                "start_time": task_info["start_time"].isoformat(),
                "duration": (datetime.now() - task_info["start_time"]).total_seconds()
            }
            active_tasks_info.append(task_details)
        
        return jsonify({
            "success": True,
            "active_tasks": active_tasks_info,
            "total_active": len(active_tasks_info),
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to get active tasks: {e}")
        return jsonify({"error": str(e)}), 500

@agent_bp.route('/tasks/completed', methods=['GET'])
def get_completed_tasks():
    """Get recently completed tasks"""
    try:
        limit = request.args.get('limit', 20, type=int)
        
        # Get recent completed tasks
        recent_tasks = agent_framework.completed_tasks[-limit:] if agent_framework.completed_tasks else []
        
        completed_tasks_info = []
        for task_entry in recent_tasks:
            task_details = {
                "task_id": task_entry["task"].id,
                "agent_id": task_entry["agent"],
                "description": task_entry["task"].description,
                "task_type": task_entry["task"].task_type,
                "priority": task_entry["task"].priority.value,
                "completion_time": task_entry["completion_time"].isoformat(),
                "success": task_entry["result"].get("success", False),
                "result_summary": task_entry["result"]
            }
            completed_tasks_info.append(task_details)
        
        return jsonify({
            "success": True,
            "completed_tasks": completed_tasks_info,
            "total_shown": len(completed_tasks_info),
            "total_completed": len(agent_framework.completed_tasks),
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to get completed tasks: {e}")
        return jsonify({"error": str(e)}), 500

# === CUSTOMER SUPPORT INTEGRATION ===

@agent_bp.route('/support/inquiry', methods=['POST'])
def handle_customer_inquiry():
    """Handle customer support inquiry via HelperBot"""
    try:
        data = request.get_json()
        
        if 'message' not in data:
            return jsonify({"error": "Missing 'message' field"}), 400
        
        user_message = data['message']
        user_id = data.get('user_id', 'anonymous')
        
        # Create customer support task
        task = create_customer_support_task(user_message, user_id)
        
        # Assign task and wait for response (simplified for demo)
        success = agent_framework.assign_task(task)
        
        if success:
            # For demo purposes, simulate immediate response
            # In production, this would be handled via callbacks or polling
            response = {
                "success": True,
                "response": "Thank you for your inquiry. Our HelperBot is processing your request and will respond shortly.",
                "task_id": task.id,
                "estimated_response_time": "1-2 minutes",
                "escalation_available": True
            }
            
            return jsonify(response)
        else:
            return jsonify({"error": "Failed to process inquiry"}), 500
            
    except Exception as e:
        logger.error(f"Failed to handle customer inquiry: {e}")
        return jsonify({"error": str(e)}), 500

@agent_bp.route('/support/escalate', methods=['POST'])
def escalate_to_human():
    """Escalate customer inquiry to human agent"""
    try:
        data = request.get_json()
        
        task_id = data.get('task_id')
        reason = data.get('reason', 'User requested escalation')
        
        # Log escalation (in production, this would trigger human agent notification)
        logger.info(f"Escalating task {task_id} to human agent: {reason}")
        
        return jsonify({
            "success": True,
            "message": "Inquiry escalated to human agent",
            "estimated_response_time": "15-30 minutes",
            "ticket_id": f"HUMAN_{int(datetime.now().timestamp())}",
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to escalate inquiry: {e}")
        return jsonify({"error": str(e)}), 500

# === SYSTEM MAINTENANCE ===

@agent_bp.route('/maintenance/security-scan', methods=['POST'])
def trigger_security_scan():
    """Trigger security scan via GuardianBot"""
    try:
        data = request.get_json() or {}
        scan_type = data.get('scan_type', 'routine')
        
        # Create security scan task
        task = create_security_scan_task()
        task.payload['scan_type'] = scan_type
        
        # Assign task
        success = agent_framework.assign_task(task)
        
        if success:
            return jsonify({
                "success": True,
                "task_id": task.id,
                "scan_type": scan_type,
                "message": "Security scan initiated",
                "estimated_completion": "2-5 minutes",
                "timestamp": datetime.now().isoformat()
            })
        else:
            return jsonify({"error": "Failed to initiate security scan"}), 500
            
    except Exception as e:
        logger.error(f"Failed to trigger security scan: {e}")
        return jsonify({"error": str(e)}), 500

@agent_bp.route('/maintenance/system-repair', methods=['POST'])
def trigger_system_repair():
    """Trigger system repair via SelfHealerBot"""
    try:
        data = request.get_json()
        
        if 'error_description' not in data:
            return jsonify({"error": "Missing 'error_description' field"}), 400
        
        error_description = data['error_description']
        error_logs = data.get('error_logs', [])
        
        # Create system repair task
        task = create_system_repair_task(error_description, error_logs)
        
        # Assign task
        success = agent_framework.assign_task(task)
        
        if success:
            return jsonify({
                "success": True,
                "task_id": task.id,
                "error_description": error_description,
                "message": "System repair initiated",
                "estimated_completion": "3-10 minutes",
                "auto_fix_enabled": True,
                "timestamp": datetime.now().isoformat()
            })
        else:
            return jsonify({"error": "Failed to initiate system repair"}), 500
            
    except Exception as e:
        logger.error(f"Failed to trigger system repair: {e}")
        return jsonify({"error": str(e)}), 500

@agent_bp.route('/maintenance/performance-optimization', methods=['POST'])
def trigger_performance_optimization():
    """Trigger system performance optimization"""
    try:
        data = request.get_json() or {}
        optimization_type = data.get('type', 'general')
        
        # Create performance optimization task
        from ai_agents.agent_framework import AgentTask
        task = AgentTask(
            id=f"optimize_{int(datetime.now().timestamp() * 1000)}",
            agent_type=AgentType.SELF_HEALER,
            task_type="optimize_performance",
            description=f"System performance optimization: {optimization_type}",
            priority=AgentPriority.MEDIUM,
            payload={"type": optimization_type},
            created_at=datetime.now()
        )
        
        # Assign task
        success = agent_framework.assign_task(task)
        
        if success:
            return jsonify({
                "success": True,
                "task_id": task.id,
                "optimization_type": optimization_type,
                "message": "Performance optimization initiated",
                "estimated_completion": "5-15 minutes",
                "timestamp": datetime.now().isoformat()
            })
        else:
            return jsonify({"error": "Failed to initiate performance optimization"}), 500
            
    except Exception as e:
        logger.error(f"Failed to trigger performance optimization: {e}")
        return jsonify({"error": str(e)}), 500

# === ANALYTICS & INSIGHTS ===

@agent_bp.route('/analytics/performance', methods=['GET'])
def get_framework_analytics():
    """Get framework performance analytics"""
    try:
        # Calculate overall framework metrics
        total_agents = len(agent_framework.agents)
        active_agents = len([a for a in agent_framework.agents.values() if a.status == AgentStatus.ACTIVE])
        idle_agents = len([a for a in agent_framework.agents.values() if a.status == AgentStatus.IDLE])
        busy_agents = len([a for a in agent_framework.agents.values() if a.status == AgentStatus.BUSY])
        
        # Calculate average success rate
        success_rates = [agent.metadata.success_rate for agent in agent_framework.agents.values()]
        avg_success_rate = sum(success_rates) / len(success_rates) if success_rates else 0
        
        # Calculate total tasks completed
        total_tasks = sum(agent.metadata.tasks_completed for agent in agent_framework.agents.values())
        
        analytics = {
            "framework_metrics": {
                "total_agents": total_agents,
                "active_agents": active_agents,
                "idle_agents": idle_agents,
                "busy_agents": busy_agents,
                "average_success_rate": round(avg_success_rate, 2),
                "total_tasks_completed": total_tasks,
                "tasks_in_queue": agent_framework.task_queue.qsize(),
                "active_tasks": len(agent_framework.active_tasks)
            },
            "agent_breakdown": {
                "customer_service": len([a for a in agent_framework.agents.values() if a.metadata.agent_type == AgentType.HELPER_BOT]),
                "security_monitoring": len([a for a in agent_framework.agents.values() if a.metadata.agent_type == AgentType.GUARDIAN_BOT]),
                "system_repair": len([a for a in agent_framework.agents.values() if a.metadata.agent_type == AgentType.SELF_HEALER])
            },
            "monetization_breakdown": {
                "free_tier": len([a for a in agent_framework.agents.values() if a.metadata.monetization_tier == "free"]),
                "pro_tier": len([a for a in agent_framework.agents.values() if a.metadata.monetization_tier == "pro"]),
                "enterprise_tier": len([a for a in agent_framework.agents.values() if a.metadata.monetization_tier == "enterprise"])
            }
        }
        
        return jsonify({
            "success": True,
            "analytics": analytics,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to get framework analytics: {e}")
        return jsonify({"error": str(e)}), 500

@agent_bp.route('/capabilities', methods=['GET'])
def list_framework_capabilities():
    """List all available agent types and capabilities"""
    try:
        capabilities_info = {
            "agent_types": [
                {
                    "type": agent_type.value,
                    "description": f"Specialized agent for {agent_type.value.replace('_', ' ')}"
                }
                for agent_type in AgentType
            ],
            "capabilities": [
                {
                    "capability": cap.value,
                    "description": f"Ability to perform {cap.value.replace('_', ' ')} tasks"
                }
                for cap in AgentCapability
            ],
            "priority_levels": [
                {
                    "level": priority.name,
                    "value": priority.value,
                    "description": f"Priority level {priority.value} - {priority.name.lower()}"
                }
                for priority in AgentPriority
            ]
        }
        
        return jsonify({
            "success": True,
            "capabilities": capabilities_info,
            "total_agent_types": len(AgentType),
            "total_capabilities": len(AgentCapability),
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to list capabilities: {e}")
        return jsonify({"error": str(e)}), 500

# Register blueprint
def register_agent_routes(app):
    """Register AI agent routes with Flask app"""
    app.register_blueprint(agent_bp)
    logger.info("✅ AI Agent Framework routes registered")

# Export for use in main app
__all__ = ['agent_bp', 'register_agent_routes']
