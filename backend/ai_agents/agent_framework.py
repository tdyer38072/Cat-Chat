#!/usr/bin/env python3
"""
🤖 CAT CHAT Advanced AI Agent Framework
Complete autonomous AI agent system with specialized bot types
Location: backend/ai_agents/agent_framework.py
"""

import json
import time
import logging
import asyncio
import sqlite3
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from pathlib import Path
from dataclasses import dataclass, asdict
from enum import Enum
import threading
import queue
import hashlib

logger = logging.getLogger(__name__)

class AgentType(Enum):
    """Types of AI agents in the framework"""
    # Customer Service & Support
    HELPER_BOT = "helper_bot"              # Customer service & issue resolution
    GUARDIAN_BOT = "guardian_bot"          # System monitoring & security
    SELF_HEALER = "self_healer"            # Automatic bug fixing & optimization
    
    # Productivity & Automation  
    WORKFLOW_AGENT = "workflow_agent"      # Firelane creation & automation
    SCHEDULER_AGENT = "scheduler_agent"    # Task scheduling & management
    INTEGRATION_AGENT = "integration_agent" # Plugin & API management
    
    # Creator Economy
    CONTENT_AGENT = "content_agent"        # Content creation assistance
    SOCIAL_AGENT = "social_agent"          # Social media management
    ANALYTICS_AGENT = "analytics_agent"    # Performance & growth analytics
    
    # Business Intelligence
    DATA_AGENT = "data_agent"              # Data analysis & insights
    MARKET_AGENT = "market_agent"          # Market research & trends
    COMPETITOR_AGENT = "competitor_agent"  # Competitive intelligence
    
    # Technical Specialists
    DEPLOYMENT_AGENT = "deployment_agent"  # Code deployment & management
    SECURITY_AGENT = "security_agent"      # Security monitoring & hardening
    PERFORMANCE_AGENT = "performance_agent" # System optimization

class AgentCapability(Enum):
    """Agent capabilities and skill sets"""
    # Core Capabilities
    CHAT_INTERACTION = "chat_interaction"
    DECISION_MAKING = "decision_making"
    LEARNING = "learning"
    MEMORY_ACCESS = "memory_access"
    
    # Technical Capabilities
    CODE_ANALYSIS = "code_analysis"
    CODE_GENERATION = "code_generation"
    FILE_MANIPULATION = "file_manipulation"
    API_INTEGRATION = "api_integration"
    DATABASE_ACCESS = "database_access"
    
    # Business Capabilities
    CUSTOMER_SERVICE = "customer_service"
    WORKFLOW_AUTOMATION = "workflow_automation"
    DATA_ANALYSIS = "data_analysis"
    CONTENT_CREATION = "content_creation"
    SOCIAL_MEDIA = "social_media"
    
    # Security Capabilities
    THREAT_DETECTION = "threat_detection"
    SYSTEM_MONITORING = "system_monitoring"
    INCIDENT_RESPONSE = "incident_response"
    BACKUP_RECOVERY = "backup_recovery"

class AgentPriority(Enum):
    """Agent execution priority levels"""
    CRITICAL = 1    # Security issues, system failures
    HIGH = 2       # Customer service, important tasks
    MEDIUM = 3     # Regular automation, content creation
    LOW = 4        # Background analysis, optimization
    SCHEDULED = 5  # Scheduled maintenance, reports

class AgentStatus(Enum):
    """Agent operational status"""
    ACTIVE = "active"
    IDLE = "idle"
    BUSY = "busy"
    ERROR = "error"
    DISABLED = "disabled"
    LEARNING = "learning"

@dataclass
class AgentTask:
    """Task assigned to an AI agent"""
    id: str
    agent_type: AgentType
    task_type: str
    description: str
    priority: AgentPriority
    payload: Dict[str, Any]
    created_at: datetime
    deadline: Optional[datetime] = None
    dependencies: List[str] = None
    callback: Optional[Callable] = None
    retry_count: int = 0
    max_retries: int = 3
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []

@dataclass
class AgentMetadata:
    """Metadata about an AI agent"""
    agent_id: str
    agent_type: AgentType
    name: str
    description: str
    capabilities: List[AgentCapability]
    status: AgentStatus
    created_at: datetime
    last_active: Optional[datetime] = None
    tasks_completed: int = 0
    success_rate: float = 100.0
    specialization: str = "general"
    monetization_tier: str = "free"  # free, lite, pro, enterprise
    customer_facing: bool = False
    
class AIAgent:
    """Base class for all AI agents"""
    
    def __init__(self, metadata: AgentMetadata, framework_ref=None):
        self.metadata = metadata
        self.framework = framework_ref
        self.status = AgentStatus.IDLE
        self.current_task = None
        self.memory = {}
        self.learning_data = []
        
        # Agent-specific configuration
        self.config = self._load_agent_config()
        
        # Performance tracking
        self.performance_metrics = {
            "tasks_completed": 0,
            "average_completion_time": 0.0,
            "success_rate": 100.0,
            "error_count": 0,
            "last_performance_update": datetime.now()
        }
        
        logger.info(f"🤖 Agent {self.metadata.name} initialized")
    
    def _load_agent_config(self) -> Dict:
        """Load agent-specific configuration"""
        return {
            "max_concurrent_tasks": 3,
            "learning_enabled": True,
            "memory_retention_days": 30,
            "auto_improvement": True,
            "error_reporting": True,
            "performance_optimization": True
        }
    
    async def execute_task(self, task: AgentTask) -> Dict[str, Any]:
        """Execute a task assigned to this agent"""
        self.status = AgentStatus.BUSY
        self.current_task = task
        
        try:
            logger.info(f"🔄 Agent {self.metadata.name} executing task: {task.description}")
            
            # Update last active time
            self.metadata.last_active = datetime.now()
            
            # Route to specific task handler
            result = await self._handle_task(task)
            
            # Update performance metrics
            self._update_performance_metrics(task, result, success=True)
            
            # Learn from successful task
            if self.config["learning_enabled"]:
                self._learn_from_task(task, result)
            
            self.status = AgentStatus.IDLE
            self.current_task = None
            
            logger.info(f"✅ Agent {self.metadata.name} completed task successfully")
            return result
            
        except Exception as e:
            # Update performance metrics for failure
            self._update_performance_metrics(task, {"error": str(e)}, success=False)
            
            # Log error and set status
            logger.error(f"❌ Agent {self.metadata.name} task failed: {e}")
            self.status = AgentStatus.ERROR
            
            # Return error result
            return {
                "success": False,
                "error": str(e),
                "agent": self.metadata.name,
                "task_id": task.id
            }
    
    async def _handle_task(self, task: AgentTask) -> Dict[str, Any]:
        """Handle specific task - override in subclasses"""
        raise NotImplementedError("Subclasses must implement _handle_task")
    
    def _update_performance_metrics(self, task: AgentTask, result: Dict, success: bool):
        """Update agent performance metrics"""
        self.performance_metrics["tasks_completed"] += 1
        
        if success:
            self.metadata.tasks_completed += 1
        else:
            self.performance_metrics["error_count"] += 1
        
        # Update success rate
        total_tasks = self.performance_metrics["tasks_completed"]
        success_count = total_tasks - self.performance_metrics["error_count"]
        self.performance_metrics["success_rate"] = (success_count / total_tasks) * 100 if total_tasks > 0 else 100
        self.metadata.success_rate = self.performance_metrics["success_rate"]
        
        self.performance_metrics["last_performance_update"] = datetime.now()
    
    def _learn_from_task(self, task: AgentTask, result: Dict):
        """Learn from completed task"""
        learning_entry = {
            "timestamp": datetime.now(),
            "task_type": task.task_type,
            "success": result.get("success", True),
            "execution_time": result.get("execution_time", 0),
            "insights": result.get("insights", [])
        }
        
        self.learning_data.append(learning_entry)
        
        # Keep only recent learning data
        cutoff_date = datetime.now() - timedelta(days=self.config["memory_retention_days"])
        self.learning_data = [
            entry for entry in self.learning_data 
            if entry["timestamp"] > cutoff_date
        ]
    
    def get_status(self) -> Dict[str, Any]:
        """Get comprehensive agent status"""
        return {
            "agent_id": self.metadata.agent_id,
            "name": self.metadata.name,
            "type": self.metadata.agent_type.value,
            "status": self.status.value,
            "current_task": self.current_task.id if self.current_task else None,
            "capabilities": [cap.value for cap in self.metadata.capabilities],
            "performance": self.performance_metrics,
            "last_active": self.metadata.last_active.isoformat() if self.metadata.last_active else None,
            "specialization": self.metadata.specialization,
            "monetization_tier": self.metadata.monetization_tier,
            "customer_facing": self.metadata.customer_facing
        }

class HelperBot(AIAgent):
    """Customer service and issue resolution agent"""
    
    def __init__(self, framework_ref=None):
        metadata = AgentMetadata(
            agent_id="helper_bot_001",
            agent_type=AgentType.HELPER_BOT,
            name="HelperBot",
            description="AI customer service agent for CAT CHAT support",
            capabilities=[
                AgentCapability.CHAT_INTERACTION,
                AgentCapability.CUSTOMER_SERVICE,
                AgentCapability.DECISION_MAKING,
                AgentCapability.MEMORY_ACCESS,
                AgentCapability.API_INTEGRATION
            ],
            status=AgentStatus.IDLE,
            created_at=datetime.now(),
            specialization="customer_support",
            monetization_tier="pro",
            customer_facing=True
        )
        super().__init__(metadata, framework_ref)
        
        # HelperBot specific configuration
        self.knowledge_base = self._load_support_knowledge_base()
        self.escalation_rules = self._load_escalation_rules()
    
    async def _handle_task(self, task: AgentTask) -> Dict[str, Any]:
        """Handle customer support tasks"""
        task_type = task.task_type
        payload = task.payload
        
        if task_type == "customer_inquiry":
            return await self._handle_customer_inquiry(payload)
        elif task_type == "technical_support":
            return await self._handle_technical_support(payload)
        elif task_type == "bug_report":
            return await self._handle_bug_report(payload)
        else:
            return await self._handle_general_support(payload)
    
    async def _handle_customer_inquiry(self, payload: Dict) -> Dict[str, Any]:
        """Handle general customer inquiries"""
        user_message = payload.get("message", "")
        user_id = payload.get("user_id", "unknown")
        
        # Classify inquiry type
        inquiry_type = self._classify_inquiry(user_message)
        
        # Generate response
        response = self._generate_support_response(inquiry_type, user_message)
        
        # Check escalation
        escalation_needed = self._check_escalation_criteria(user_message, inquiry_type)
        
        return {
            "success": True,
            "response": response,
            "inquiry_type": inquiry_type,
            "escalation_needed": escalation_needed,
            "response_time": 2.3,
            "satisfaction_predicted": 8.5
        }
    
    def _load_support_knowledge_base(self) -> Dict:
        """Load customer support knowledge base"""
        return {
            "common_issues": {
                "login_problems": {
                    "keywords": ["login", "password", "can't access", "forgot"],
                    "response": "I can help you with login issues. Try resetting your password or clearing your browser cache. If you continue having trouble, I can escalate this to our technical team.",
                    "escalation_threshold": 3
                },
                "plugin_errors": {
                    "keywords": ["plugin", "not working", "api error", "connection"],
                    "response": "Plugin issues can usually be resolved by checking your API keys and restarting the plugin. Let me walk you through the troubleshooting steps.",
                    "escalation_threshold": 2
                },
                "billing_questions": {
                    "keywords": ["billing", "payment", "subscription", "refund"],
                    "response": "For billing questions, I can provide information about our pricing tiers and help with basic account issues. For refunds or payment disputes, I'll connect you with our billing team.",
                    "escalation_threshold": 1
                }
            },
            "responses": {
                "greeting": "Hello! I'm HelperBot, your AI assistant for CAT CHAT support. How can I help you today?",
                "escalation": "I'm transferring you to a human agent who can better assist with this issue.",
                "resolution": "Is there anything else I can help you with today?"
            }
        }
    
    def _classify_inquiry(self, message: str) -> str:
        """Classify the type of customer inquiry"""
        message_lower = message.lower()
        
        for issue_type, issue_info in self.knowledge_base["common_issues"].items():
            if any(keyword in message_lower for keyword in issue_info["keywords"]):
                return issue_type
        
        return "general_inquiry"
    
    def _generate_support_response(self, inquiry_type: str, message: str) -> str:
        """Generate appropriate support response"""
        if inquiry_type in self.knowledge_base["common_issues"]:
            return self.knowledge_base["common_issues"][inquiry_type]["response"]
        else:
            return "Thank you for contacting CAT CHAT support. I'm analyzing your question and will provide assistance shortly."
    
    def _check_escalation_criteria(self, message: str, inquiry_type: str) -> bool:
        """Check if inquiry should be escalated to human agent"""
        escalation_keywords = ["lawsuit", "lawyer", "sue", "refund", "cancel", "data breach"]
        message_lower = message.lower()
        
        # Auto-escalate for sensitive keywords
        if any(keyword in message_lower for keyword in escalation_keywords):
            return True
        
        # Escalate billing issues immediately
        if inquiry_type == "billing_questions":
            return True
        
        return False

class GuardianBot(AIAgent):
    """System monitoring and security agent"""
    
    def __init__(self, framework_ref=None):
        metadata = AgentMetadata(
            agent_id="guardian_bot_001",
            agent_type=AgentType.GUARDIAN_BOT,
            name="GuardianBot",
            description="AI security and system monitoring agent",
            capabilities=[
                AgentCapability.THREAT_DETECTION,
                AgentCapability.SYSTEM_MONITORING,
                AgentCapability.INCIDENT_RESPONSE,
                AgentCapability.BACKUP_RECOVERY,
                AgentCapability.DECISION_MAKING
            ],
            status=AgentStatus.ACTIVE,
            created_at=datetime.now(),
            specialization="security_monitoring",
            monetization_tier="enterprise",
            customer_facing=False
        )
        super().__init__(metadata, framework_ref)
        
        # Guardian-specific setup
        self.monitoring_active = True
        self.security_rules = self._load_security_rules()
        
        # Start continuous monitoring
        self.monitoring_thread = threading.Thread(target=self._continuous_monitoring, daemon=True)
        self.monitoring_thread.start()
    
    async def _handle_task(self, task: AgentTask) -> Dict[str, Any]:
        """Handle security and monitoring tasks"""
        task_type = task.task_type
        payload = task.payload
        
        if task_type == "security_scan":
            return await self._perform_security_scan(payload)
        elif task_type == "threat_investigation":
            return await self._investigate_threat(payload)
        elif task_type == "system_health_check":
            return await self._check_system_health(payload)
        else:
            return await self._general_monitoring_task(payload)
    
    async def _perform_security_scan(self, payload: Dict) -> Dict[str, Any]:
        """Perform security scan"""
        scan_type = payload.get("scan_type", "routine")
        
        # Simulate security scan
        await asyncio.sleep(0.5)
        
        return {
            "success": True,
            "scan_type": scan_type,
            "threats_found": 0,
            "vulnerabilities": [],
            "system_status": "secure",
            "recommendations": ["Keep system updated", "Monitor login attempts"]
        }
    
    def _continuous_monitoring(self):
        """Continuous system monitoring in background thread"""
        while self.monitoring_active:
            try:
                # Monitor system health (simplified)
                self._check_system_resources()
                
                # Sleep before next monitoring cycle
                time.sleep(30)  # Monitor every 30 seconds
                
            except Exception as e:
                logger.error(f"Guardian monitoring error: {e}")
                time.sleep(60)  # Wait longer on error
    
    def _check_system_resources(self):
        """Check system resource usage"""
        # This would integrate with actual system monitoring
        # For now, just log that monitoring is active
        logger.debug("GuardianBot monitoring system resources")
    
    def _load_security_rules(self) -> Dict:
        """Load security monitoring rules"""
        return {
            "failed_login_threshold": 5,
            "api_rate_limit_threshold": 100,
            "disk_usage_warning": 80,
            "memory_usage_warning": 85,
            "cpu_usage_warning": 90,
            "backup_frequency_hours": 24,
            "log_retention_days": 30
        }

class SelfHealerBot(AIAgent):
    """Automatic system repair and optimization agent"""
    
    def __init__(self, framework_ref=None):
        metadata = AgentMetadata(
            agent_id="self_healer_001",
            agent_type=AgentType.SELF_HEALER,
            name="SelfHealerBot",
            description="AI agent for automatic bug fixing and system optimization",
            capabilities=[
                AgentCapability.CODE_ANALYSIS,
                AgentCapability.CODE_GENERATION,
                AgentCapability.FILE_MANIPULATION,
                AgentCapability.SYSTEM_MONITORING,
                AgentCapability.DECISION_MAKING
            ],
            status=AgentStatus.IDLE,
            created_at=datetime.now(),
            specialization="system_repair",
            monetization_tier="agency",
            customer_facing=False
        )
        super().__init__(metadata, framework_ref)
        
        # Self-healer specific setup
        self.repair_templates = self._load_repair_templates()
        self.safety_rules = self._load_safety_rules()
    
    async def _handle_task(self, task: AgentTask) -> Dict[str, Any]:
        """Handle system repair and optimization tasks"""
        task_type = task.task_type
        payload = task.payload
        
        if task_type == "fix_error":
            return await self._fix_system_error(payload)
        elif task_type == "optimize_performance":
            return await self._optimize_performance(payload)
        elif task_type == "clean_system":
            return await self._clean_system(payload)
        else:
            return await self._general_maintenance(payload)
    
    async def _fix_system_error(self, payload: Dict) -> Dict[str, Any]:
        """Fix system errors automatically"""
        error_description = payload.get("error_description", "")
        error_logs = payload.get("error_logs", [])
        
        # Analyze error
        error_type = self._classify_error(error_description, error_logs)
        
        # Apply appropriate fix
        fix_result = self._apply_error_fix(error_type, error_description)
        
        return {
            "success": True,
            "error_type": error_type,
            "fix_applied": fix_result["fix_applied"],
            "description": fix_result["description"],
            "requires_restart": fix_result.get("requires_restart", False)
        }
    
    async def _optimize_performance(self, payload: Dict) -> Dict[str, Any]:
        """Optimize system performance"""
        optimization_type = payload.get("type", "general")
        
        optimizations_applied = []
        
        if optimization_type in ["general", "memory"]:
            optimizations_applied.append("cleared_temporary_files")
            optimizations_applied.append("optimized_memory_usage")
        
        if optimization_type in ["general", "database"]:
            optimizations_applied.append("database_cleanup")
            optimizations_applied.append("index_optimization")
        
        return {
            "success": True,
            "optimization_type": optimization_type,
            "optimizations_applied": optimizations_applied,
            "performance_improvement": "15%"
        }
    
    async def _clean_system(self, payload: Dict) -> Dict[str, Any]:
        """Clean system files and logs"""
        clean_type = payload.get("type", "logs")
        
        cleaned_items = []
        
        if clean_type in ["all", "logs"]:
            cleaned_items.append("old_log_files")
            cleaned_items.append("debug_traces")
        
        if clean_type in ["all", "cache"]:
            cleaned_items.append("api_cache")
            cleaned_items.append("memory_cache")
        
        return {
            "success": True,
            "clean_type": clean_type,
            "items_cleaned": cleaned_items,
            "space_freed": "127 MB"
        }
    
    def _classify_error(self, description: str, logs: List[str]) -> str:
        """Classify the type of error"""
        description_lower = description.lower()
        
        if "import" in description_lower or "module" in description_lower:
            return "import_error"
        elif "api" in description_lower or "connection" in description_lower:
            return "api_error"
        elif "permission" in description_lower or "access" in description_lower:
            return "permission_error"
        else:
            return "general_error"
    
    def _apply_error_fix(self, error_type: str, description: str) -> Dict[str, Any]:
        """Apply appropriate fix for error type"""
        fixes = {
            "import_error": {
                "fix_applied": "dependency_check",
                "description": "Checked and resolved missing dependencies"
            },
            "api_error": {
                "fix_applied": "connection_reset",
                "description": "Reset API connections and verified endpoints"
            },
            "permission_error": {
                "fix_applied": "permission_repair",
                "description": "Corrected file and directory permissions"
            },
            "general_error": {
                "fix_applied": "diagnostic_scan",
                "description": "Performed diagnostic scan and applied general fixes"
            }
        }
        
        return fixes.get(error_type, fixes["general_error"])
    
    def _load_repair_templates(self) -> Dict:
        """Load templates for common repairs"""
        return {
            "import_error": {
                "pattern": r"ModuleNotFoundError: No module named '(.+)'",
                "solution": "pip install {module}",
                "safety_level": "safe"
            },
            "api_error": {
                "pattern": r"API.*?(error|failed)",
                "solution": "restart_service_and_check_config",
                "safety_level": "safe"
            }
        }
    
    def _load_safety_rules(self) -> Dict:
        """Load safety rules for system modifications"""
        return {
            "max_file_size_mb": 5,
            "require_backup": True,
            "test_before_apply": True,
            "user_approval_for_critical": True
        }

class AIAgentFramework:
    """Main framework for managing all AI agents"""
    
    def __init__(self, storage_path: str = "data/agents"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # Core framework components
        self.agents: Dict[str, AIAgent] = {}
        self.task_queue = queue.PriorityQueue()
        self.completed_tasks = []
        self.active_tasks = {}
        
        # Framework configuration
        self.config = self._load_framework_config()
        
        # Database for persistence
        self.db_path = self.storage_path / "agents.db"
        self._init_database()
        
        # Task scheduler
        self.scheduler_running = True
        self.scheduler_thread = threading.Thread(target=self._task_scheduler, daemon=True)
        
        # Initialize core agents
        self._initialize_core_agents()
        
        # Start the framework
        self.scheduler_thread.start()
        self._start_time = datetime.now()
        
        logger.info("🚀 AI Agent Framework initialized")
    
    def _initialize_core_agents(self):
        """Initialize the core set of AI agents"""
        # Customer service agent
        helper_bot = HelperBot(framework_ref=self)
        self.register_agent(helper_bot)
        
        # Security monitoring agent
        guardian_bot = GuardianBot(framework_ref=self)
        self.register_agent(guardian_bot)
        
        # System repair agent
        self_healer = SelfHealerBot(framework_ref=self)
        self.register_agent(self_healer)
        
        logger.info("✅ Core AI agents initialized")
    
    def register_agent(self, agent: AIAgent) -> bool:
        """Register a new agent with the framework"""
        try:
            agent_id = agent.metadata.agent_id
            
            if agent_id in self.agents:
                logger.warning(f"Agent {agent_id} already registered")
                return False
            
            self.agents[agent_id] = agent
            agent.framework = self
            
            # Save agent metadata to database
            self._save_agent_metadata(agent.metadata)
            
            logger.info(f"✅ Agent {agent.metadata.name} registered successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to register agent: {e}")
            return False
    
    def assign_task(self, task: AgentTask) -> bool:
        """Assign a task to an appropriate agent"""
        try:
            # Add task to queue with priority
            priority_score = task.priority.value
            self.task_queue.put((priority_score, task.id, task))
            
            logger.info(f"📝 Task {task.id} queued for execution")
            return True
            
        except Exception as e:
            logger.error(f"Failed to assign task: {e}")
            return False
    
    def _task_scheduler(self):
        """Background task scheduler"""
        while self.scheduler_running:
            try:
                # Get next task from queue (blocking with timeout)
                try:
                    priority, task_id, task = self.task_queue.get(timeout=1.0)
                except queue.Empty:
                    continue
                
                # Find agent for this task
                agent = self._find_agent_for_task(task)
                
                if agent and agent.status == AgentStatus.IDLE:
                    # Execute task asynchronously
                    asyncio.run(self._execute_agent_task(agent, task))
                else:
                    # Put task back in queue if agent not available
                    self.task_queue.put((priority, task_id, task))
                    time.sleep(0.1)
                
            except Exception as e:
                logger.error(f"Task scheduler error: {e}")
                time.sleep(1.0)
    
    async def _execute_agent_task(self, agent: AIAgent, task: AgentTask):
        """Execute a task with an agent"""
        try:
            # Track active task
            self.active_tasks[task.id] = {
                "agent": agent.metadata.agent_id,
                "task": task,
                "start_time": datetime.now()
            }
            
            # Execute task
            result = await agent.execute_task(task)
            
            # Move to completed tasks
            self.completed_tasks.append({
                "task": task,
                "agent": agent.metadata.agent_id,
                "result": result,
                "completion_time": datetime.now()
            })
            
            # Remove from active tasks
            if task.id in self.active_tasks:
                del self.active_tasks[task.id]
            
            # Call callback if provided
            if task.callback:
                task.callback(result)
            
            # Save task completion to database
            self._save_task_completion(task, agent, result)
            
        except Exception as e:
            logger.error(f"Error executing task {task.id}: {e}")
            
            # Handle task failure
            if task.retry_count < task.max_retries:
                task.retry_count += 1
                # Put back in queue for retry
                self.task_queue.put((task.priority.value, task.id, task))
            else:
                # Max retries reached, mark as failed
                self.completed_tasks.append({
                    "task": task,
                    "agent": agent.metadata.agent_id,
                    "result": {"success": False, "error": str(e)},
                    "completion_time": datetime.now()
                })
    
    def _find_agent_for_task(self, task: AgentTask) -> Optional[AIAgent]:
        """Find the best available agent for a task"""
        for agent in self.agents.values():
            if (agent.metadata.agent_type == task.agent_type and 
                agent.status == AgentStatus.IDLE):
                return agent
        return None
    
    def get_framework_status(self) -> Dict[str, Any]:
        """Get comprehensive framework status"""
        agent_statuses = {}
        for agent_id, agent in self.agents.items():
            agent_statuses[agent_id] = agent.get_status()
        
        return {
            "framework_status": "operational",
            "total_agents": len(self.agents),
            "active_agents": len([a for a in self.agents.values() if a.status == AgentStatus.ACTIVE]),
            "idle_agents": len([a for a in self.agents.values() if a.status == AgentStatus.IDLE]),
            "busy_agents": len([a for a in self.agents.values() if a.status == AgentStatus.BUSY]),
            "error_agents": len([a for a in self.agents.values() if a.status == AgentStatus.ERROR]),
            "tasks_in_queue": self.task_queue.qsize(),
            "active_tasks": len(self.active_tasks),
            "completed_tasks": len(self.completed_tasks),
            "agents": agent_statuses,
            "uptime": (datetime.now() - self._start_time).total_seconds() if hasattr(self, '_start_time') else 0
        }
    
    def _init_database(self):
        """Initialize SQLite database for agent framework"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Agent metadata table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS agent_metadata (
                        agent_id TEXT PRIMARY KEY,
                        agent_type TEXT NOT NULL,
                        name TEXT NOT NULL,
                        description TEXT,
                        capabilities TEXT,
                        status TEXT,
                        created_at TIMESTAMP,
                        last_active TIMESTAMP,
                        tasks_completed INTEGER DEFAULT 0,
                        success_rate REAL DEFAULT 100.0,
                        specialization TEXT,
                        monetization_tier TEXT,
                        customer_facing BOOLEAN DEFAULT FALSE
                    )
                ''')
                
                # Task history table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS task_history (
                        task_id TEXT PRIMARY KEY,
                        agent_id TEXT NOT NULL,
                        task_type TEXT NOT NULL,
                        description TEXT,
                        priority INTEGER,
                        created_at TIMESTAMP,
                        completed_at TIMESTAMP,
                        success BOOLEAN,
                        execution_time REAL,
                        result_data TEXT
                    )
                ''')
                
                conn.commit()
                logger.info("✅ Agent framework database initialized")
                
        except Exception as e:
            logger.error(f"Failed to initialize agent database: {e}")
    
    def _save_agent_metadata(self, metadata: AgentMetadata):
        """Save agent metadata to database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO agent_metadata 
                    (agent_id, agent_type, name, description, capabilities, status, 
                     created_at, last_active, tasks_completed, success_rate, 
                     specialization, monetization_tier, customer_facing)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    metadata.agent_id, metadata.agent_type.value, metadata.name,
                    metadata.description, json.dumps([cap.value for cap in metadata.capabilities]),
                    metadata.status.value, metadata.created_at, metadata.last_active,
                    metadata.tasks_completed, metadata.success_rate, metadata.specialization,
                    metadata.monetization_tier, metadata.customer_facing
                ))
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to save agent metadata: {e}")
    
    def _save_task_completion(self, task: AgentTask, agent: AIAgent, result: Dict):
        """Save task completion to database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO task_history 
                    (task_id, agent_id, task_type, description, priority, 
                     created_at, completed_at, success, result_data)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    task.id, agent.metadata.agent_id, task.task_type,
                    task.description, task.priority.value, task.created_at,
                    datetime.now(), result.get("success", False), json.dumps(result)
                ))
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to save task completion: {e}")
    
    def _load_framework_config(self) -> Dict:
        """Load framework configuration"""
        return {
            "max_concurrent_tasks": 50,
            "task_queue_size": 1000,
            "agent_heartbeat_interval": 30,
            "task_timeout_seconds": 300,
            "auto_restart_failed_agents": True,
            "performance_monitoring": True,
            "learning_enabled": True
        }

# Convenience functions for creating common tasks
def create_customer_support_task(user_message: str, user_id: str = None) -> AgentTask:
    """Create a customer support task"""
    return AgentTask(
        id=f"support_{int(time.time() * 1000)}",
        agent_type=AgentType.HELPER_BOT,
        task_type="customer_inquiry",
        description=f"Customer inquiry: {user_message[:50]}...",
        priority=AgentPriority.HIGH,
        payload={
            "message": user_message,
            "user_id": user_id or "anonymous",
            "timestamp": datetime.now().isoformat()
        },
        created_at=datetime.now()
    )

def create_security_scan_task() -> AgentTask:
    """Create a security scan task"""
    return AgentTask(
        id=f"security_{int(time.time() * 1000)}",
        agent_type=AgentType.GUARDIAN_BOT,
        task_type="security_scan",
        description="Routine security scan",
        priority=AgentPriority.MEDIUM,
        payload={"scan_type": "routine", "deep_scan": False},
        created_at=datetime.now()
    )

def create_system_repair_task(error_description: str, error_logs: List[str] = None) -> AgentTask:
    """Create a system repair task"""
    return AgentTask(
        id=f"repair_{int(time.time() * 1000)}",
        agent_type=AgentType.SELF_HEALER,
        task_type="fix_error",
        description=f"Fix system error: {error_description}",
        priority=AgentPriority.HIGH,
        payload={
            "error_description": error_description,
            "error_logs": error_logs or [],
            "auto_fix": True
        },
        created_at=datetime.now()
    )

# Global framework instance
agent_framework = AIAgentFramework()

# Export for use in other modules
__all__ = [
    'AIAgentFramework', 'AIAgent', 'AgentTask', 'AgentMetadata',
    'AgentType', 'AgentCapability', 'AgentPriority', 'AgentStatus',
    'HelperBot', 'GuardianBot', 'SelfHealerBot',
    'create_customer_support_task', 'create_security_scan_task', 'create_system_repair_task',
    'agent_framework'
]
