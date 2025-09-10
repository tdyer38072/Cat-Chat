#!/usr/bin/env python3
"""
CAT CHAT Firelane Builder System
Purpose: Visual drag-and-drop workflow automation builder
Integration: Uses existing 70+ plugin ecosystem
🔮 FUTURE ENHANCEMENT: Export to FirePlace marketplace
"""

import json
import uuid
import time
import logging
import os
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
import traceback

logger = logging.getLogger(__name__)

# === FIRELANE DATA MODELS ===

@dataclass
class FirelaneStep:
    """Individual step in a Firelane workflow"""
    id: str
    plugin: str
    name: str
    inputs: Dict[str, Any]
    outputs: Dict[str, Any]
    position: Dict[str, int]  # x, y coordinates for visual builder
    connections: List[str]  # Connected step IDs
    condition: Optional[str] = None  # Conditional logic
    
class FirelaneDefinition:
    """Complete Firelane workflow definition"""
    def __init__(self, name: str, description: str = "", creator: str = "user"):
        self.id = str(uuid.uuid4())
        self.name = name
        self.description = description
        self.creator = creator
        self.created_at = time.time()
        self.updated_at = time.time()
        self.version = "1.0.0"
        self.steps: List[FirelaneStep] = []
        self.triggers: List[Dict] = []
        self.metadata: Dict = {}
        self.status = "draft"  # draft, active, archived
        
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "creator": self.creator,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "version": self.version,
            "steps": [asdict(step) for step in self.steps],
            "triggers": self.triggers,
            "metadata": self.metadata,
            "status": self.status
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        firelane = cls(
            name=data["name"],
            description=data.get("description", ""),
            creator=data.get("creator", "user")
        )
        firelane.id = data["id"]
        firelane.created_at = data["created_at"]
        firelane.updated_at = data["updated_at"]
        firelane.version = data.get("version", "1.0.0")
        firelane.triggers = data.get("triggers", [])
        firelane.metadata = data.get("metadata", {})
        firelane.status = data.get("status", "draft")
        
        # Convert steps back to FirelaneStep objects
        for step_data in data.get("steps", []):
            step = FirelaneStep(
                id=step_data["id"],
                plugin=step_data["plugin"],
                name=step_data["name"],
                inputs=step_data["inputs"],
                outputs=step_data["outputs"],
                position=step_data["position"],
                connections=step_data["connections"],
                condition=step_data.get("condition")
            )
            firelane.steps.append(step)
        
        return firelane

# === FIRELANE MANAGER ===

class FirelaneManager:
    """Manages Firelane creation, execution, and storage"""
    
    def __init__(self):
        self.firelanes_dir = Path("data/firelanes")
        self.firelanes_dir.mkdir(parents=True, exist_ok=True)
        self.templates_dir = Path("data/firelane_templates")
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        
        # Load available plugins
        self.available_plugins = self._load_available_plugins()
        
        # Create default templates
        self._create_default_templates()
        
        logger.info(f"✅ Firelane Manager initialized with {len(self.available_plugins)} plugins")
    
    def _load_available_plugins(self) -> Dict[str, Dict]:
        """Load all available plugins and their capabilities"""
        plugins = {}
        
        try:
            # Load plugin config
            config_path = Path("plugins/plugin_config.json")
            if config_path.exists():
                with open(config_path, 'r') as f:
                    config = json.load(f)
                
                # Process each plugin
                for plugin_name, plugin_config in config.items():
                    if plugin_name == "tier_features":
                        continue
                        
                    # Add plugin metadata for Firelane builder
                    plugins[plugin_name] = {
                        "name": plugin_name,
                        "enabled": plugin_config.get("enabled", False),
                        "tier_required": plugin_config.get("tier_required", "lite"),
                        "preferred_tasks": plugin_config.get("preferred_tasks", []),
                        "bundle": plugin_config.get("bundle", "core"),
                        "category": self._categorize_plugin(plugin_name, plugin_config),
                        "inputs": self._get_plugin_inputs(plugin_name),
                        "outputs": self._get_plugin_outputs(plugin_name),
                        "icon": self._get_plugin_icon(plugin_name),
                        "description": self._get_plugin_description(plugin_name)
                    }
        except Exception as e:
            logger.error(f"Error loading plugins: {e}")
        
        return plugins
    
    def _categorize_plugin(self, plugin_name: str, config: Dict) -> str:
        """Categorize plugin for UI organization"""
        bundle = config.get("bundle", "")
        
        if "communication" in bundle:
            return "Communication"
        elif "automation" in bundle:
            return "Automation"
        elif "ai" in bundle or plugin_name in ["claude", "openai", "anthropic"]:
            return "AI & ML"
        elif "database" in bundle or plugin_name in ["mongodb", "postgresql", "mysql"]:
            return "Data & Storage"
        elif "payment" in bundle:
            return "Payments"
        elif "design" in bundle:
            return "Design & Media"
        elif "developer" in bundle:
            return "Development"
        elif "analytics" in bundle:
            return "Analytics"
        elif "ecommerce" in bundle:
            return "E-commerce"
        elif "cloud" in bundle:
            return "Cloud Services"
        else:
            return "Utilities"
    
    def _get_plugin_inputs(self, plugin_name: str) -> List[Dict]:
        """Get expected inputs for a plugin"""
        # Define common input patterns
        input_patterns = {
            "openai": [
                {"name": "prompt", "type": "text", "required": True},
                {"name": "model", "type": "select", "options": ["gpt-4o", "gpt-4-turbo"], "default": "gpt-4o"},
                {"name": "max_tokens", "type": "number", "default": 1000}
            ],
            "claude": [
                {"name": "prompt", "type": "text", "required": True},
                {"name": "model", "type": "select", "options": ["claude-3-opus-20240229", "claude-3-sonnet-20240229"], "default": "claude-3-sonnet-20240229"},
                {"name": "max_tokens", "type": "number", "default": 4096}
            ],
            "slack": [
                {"name": "channel", "type": "text", "required": True},
                {"name": "message", "type": "text", "required": True},
                {"name": "username", "type": "text", "default": "CAT CHAT Bot"}
            ],
            "email": [
                {"name": "to", "type": "email", "required": True},
                {"name": "subject", "type": "text", "required": True},
                {"name": "body", "type": "textarea", "required": True}
            ],
            "github": [
                {"name": "repo", "type": "text", "required": True},
                {"name": "action", "type": "select", "options": ["create_issue", "create_pr", "get_info"], "required": True}
            ],
            "notion": [
                {"name": "page_id", "type": "text"},
                {"name": "content", "type": "textarea"},
                {"name": "action", "type": "select", "options": ["create_page", "update_page", "search"], "required": True}
            ]
        }
        
        return input_patterns.get(plugin_name, [
            {"name": "input_data", "type": "text", "required": True}
        ])
    
    def _get_plugin_outputs(self, plugin_name: str) -> List[str]:
        """Get expected outputs for a plugin"""
        output_patterns = {
            "openai": ["response", "model_used", "tokens_used"],
            "claude": ["response", "model_used", "tokens_used"],
            "slack": ["message_id", "channel", "timestamp"],
            "email": ["message_id", "status"],
            "github": ["result", "url", "id"],
            "notion": ["page_id", "url", "status"]
        }
        
        return output_patterns.get(plugin_name, ["result", "status"])
    
    def _get_plugin_icon(self, plugin_name: str) -> str:
        """Get icon for plugin"""
        icons = {
            "openai": "🤖", "claude": "🧠", "anthropic": "🤖",
            "slack": "💬", "discord": "🎮", "telegram": "📱",
            "email": "📧", "sendgrid": "📧", "mailchimp": "📮",
            "github": "🐙", "gitlab": "🦊", "bitbucket": "🪣",
            "notion": "📝", "obsidian": "🔗", "roam": "🧭",
            "stripe": "💳", "paypal": "💰", "square": "⬜",
            "youtube": "📺", "vimeo": "🎬", "twitch": "🎮",
            "figma": "🎨", "canva": "🖼️", "adobe": "🎭",
            "zoom": "📹", "teams": "👥", "calendly": "📅",
            "hubspot": "🎯", "salesforce": "☁️", "pipedrive": "📊",
            "shopify": "🛒", "woocommerce": "🛍️", "etsy": "🎨",
            "aws": "☁️", "gcp": "🌐", "azure": "🔷",
            "mongodb": "🍃", "postgresql": "🐘", "mysql": "🐬"
        }
        
        return icons.get(plugin_name, "🔧")
    
    def _get_plugin_description(self, plugin_name: str) -> str:
        """Get description for plugin"""
        descriptions = {
            "openai": "OpenAI GPT models for text generation and completion",
            "claude": "Anthropic Claude for advanced reasoning and analysis",
            "slack": "Send messages and notifications to Slack channels",
            "email": "Send emails and manage email communications",
            "github": "Interact with GitHub repositories, issues, and PRs",
            "notion": "Create and manage Notion pages and databases",
            "stripe": "Process payments and manage subscriptions",
            "youtube": "Upload videos and manage YouTube content",
            "figma": "Access Figma designs and collaborate on projects"
        }
        
        return descriptions.get(plugin_name, f"Integration with {plugin_name.title()}")
    
    def _create_default_templates(self):
        """Create default Firelane templates"""
        templates = [
            {
                "name": "AI Content Generator",
                "description": "Generate content using AI and save to Notion",
                "category": "Content Creation",
                "steps": [
                    {
                        "plugin": "openai",
                        "name": "Generate Content",
                        "position": {"x": 100, "y": 100}
                    },
                    {
                        "plugin": "notion",
                        "name": "Save to Notion",
                        "position": {"x": 300, "y": 100}
                    }
                ]
            },
            {
                "name": "Social Media Automation",
                "description": "Generate content and post to multiple platforms",
                "category": "Marketing",
                "steps": [
                    {
                        "plugin": "claude",
                        "name": "Generate Post",
                        "position": {"x": 100, "y": 100}
                    },
                    {
                        "plugin": "slack",
                        "name": "Post to Slack",
                        "position": {"x": 300, "y": 50}
                    },
                    {
                        "plugin": "email",
                        "name": "Send Newsletter",
                        "position": {"x": 300, "y": 150}
                    }
                ]
            },
            {
                "name": "Code Review Automation",
                "description": "Automated code review and issue creation",
                "category": "Development",
                "steps": [
                    {
                        "plugin": "github",
                        "name": "Get PR",
                        "position": {"x": 100, "y": 100}
                    },
                    {
                        "plugin": "claude",
                        "name": "Review Code",
                        "position": {"x": 300, "y": 100}
                    },
                    {
                        "plugin": "slack",
                        "name": "Notify Team",
                        "position": {"x": 500, "y": 100}
                    }
                ]
            }
        ]
        
        for template in templates:
            template_path = self.templates_dir / f"{template['name'].lower().replace(' ', '_')}.json"
            if not template_path.exists():
                with open(template_path, 'w') as f:
                    json.dump(template, f, indent=2)
    
    def get_available_plugins(self) -> Dict[str, Dict]:
        """Get all available plugins for the builder"""
        return self.available_plugins
    
    def get_plugin_categories(self) -> Dict[str, List[str]]:
        """Get plugins organized by category"""
        categories = {}
        for plugin_name, plugin_info in self.available_plugins.items():
            category = plugin_info["category"]
            if category not in categories:
                categories[category] = []
            categories[category].append(plugin_name)
        return categories
    
    def create_firelane(self, name: str, description: str = "", creator: str = "user") -> str:
        """Create a new Firelane"""
        firelane = FirelaneDefinition(name, description, creator)
        self._save_firelane(firelane)
        logger.info(f"✅ Created Firelane: {name} ({firelane.id})")
        return firelane.id
    
    def save_firelane(self, firelane_data: Dict) -> bool:
        """Save Firelane from frontend data"""
        try:
            firelane = FirelaneDefinition.from_dict(firelane_data)
            firelane.updated_at = time.time()
            self._save_firelane(firelane)
            logger.info(f"✅ Saved Firelane: {firelane.name}")
            return True
        except Exception as e:
            logger.error(f"❌ Error saving Firelane: {e}")
            return False
    
    def _save_firelane(self, firelane: FirelaneDefinition):
        """Save Firelane to disk"""
        file_path = self.firelanes_dir / f"{firelane.id}.json"
        with open(file_path, 'w') as f:
            json.dump(firelane.to_dict(), f, indent=2)
    
    def load_firelane(self, firelane_id: str) -> Optional[Dict]:
        """Load a specific Firelane"""
        try:
            file_path = self.firelanes_dir / f"{firelane_id}.json"
            if file_path.exists():
                with open(file_path, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Error loading Firelane {firelane_id}: {e}")
        return None
    
    def list_firelanes(self, creator: str = None) -> List[Dict]:
        """List all Firelanes"""
        firelanes = []
        try:
            for file_path in self.firelanes_dir.glob("*.json"):
                with open(file_path, 'r') as f:
                    firelane_data = json.load(f)
                    if creator is None or firelane_data.get("creator") == creator:
                        # Return summary info
                        firelanes.append({
                            "id": firelane_data["id"],
                            "name": firelane_data["name"],
                            "description": firelane_data["description"],
                            "creator": firelane_data["creator"],
                            "created_at": firelane_data["created_at"],
                            "updated_at": firelane_data["updated_at"],
                            "status": firelane_data["status"],
                            "step_count": len(firelane_data.get("steps", []))
                        })
        except Exception as e:
            logger.error(f"Error listing Firelanes: {e}")
        
        return sorted(firelanes, key=lambda x: x["updated_at"], reverse=True)
    
    def delete_firelane(self, firelane_id: str) -> bool:
        """Delete a Firelane"""
        try:
            file_path = self.firelanes_dir / f"{firelane_id}.json"
            if file_path.exists():
                file_path.unlink()
                logger.info(f"✅ Deleted Firelane: {firelane_id}")
                return True
        except Exception as e:
            logger.error(f"Error deleting Firelane {firelane_id}: {e}")
        return False
    
    def execute_firelane(self, firelane_id: str, initial_inputs: Dict = None) -> Dict:
        """Execute a Firelane workflow"""
        try:
            firelane_data = self.load_firelane(firelane_id)
            if not firelane_data:
                return {"success": False, "error": "Firelane not found"}
            
            firelane = FirelaneDefinition.from_dict(firelane_data)
            
            # Execute workflow
            execution_id = str(uuid.uuid4())
            logger.info(f"🚀 Executing Firelane: {firelane.name} ({execution_id})")
            
            results = {}
            step_results = {}
            
            # Sort steps by execution order (basic topological sort)
            execution_order = self._get_execution_order(firelane.steps)
            
            for step in execution_order:
                try:
                    # Prepare inputs for this step
                    step_inputs = step.inputs.copy()
                    
                    # Inject outputs from previous steps
                    for connection in step.connections:
                        if connection in step_results:
                            step_inputs.update(step_results[connection])
                    
                    # Inject initial inputs if this is the first step
                    if initial_inputs and not step.connections:
                        step_inputs.update(initial_inputs)
                    
                    # Execute the plugin
                    plugin_result = self._execute_plugin(step.plugin, step_inputs)
                    step_results[step.id] = plugin_result
                    
                    logger.info(f"✅ Step '{step.name}' completed")
                    
                except Exception as e:
                    logger.error(f"❌ Step '{step.name}' failed: {e}")
                    step_results[step.id] = {"error": str(e), "success": False}
            
            results = {
                "success": True,
                "execution_id": execution_id,
                "firelane_id": firelane_id,
                "firelane_name": firelane.name,
                "step_results": step_results,
                "executed_at": time.time()
            }
            
            logger.info(f"🎉 Firelane execution completed: {execution_id}")
            return results
            
        except Exception as e:
            logger.error(f"❌ Firelane execution failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "traceback": traceback.format_exc()
            }
    
    def _get_execution_order(self, steps: List[FirelaneStep]) -> List[FirelaneStep]:
        """Get steps in execution order (topological sort)"""
        # Simple implementation - can be enhanced for complex workflows
        ordered_steps = []
        remaining_steps = steps.copy()
        
        while remaining_steps:
            # Find steps with no dependencies or all dependencies satisfied
            ready_steps = []
            for step in remaining_steps:
                if not step.connections or all(
                    any(s.id == conn for s in ordered_steps) for conn in step.connections
                ):
                    ready_steps.append(step)
            
            if not ready_steps:
                # Handle circular dependencies or errors
                ready_steps = [remaining_steps[0]]
            
            for step in ready_steps:
                ordered_steps.append(step)
                remaining_steps.remove(step)
        
        return ordered_steps
    
    def _execute_plugin(self, plugin_name: str, inputs: Dict) -> Dict:
        """Execute a specific plugin with given inputs"""
        try:
            # Import and execute the plugin
            plugin_module = __import__(f"plugins.{plugin_name}_plugin", fromlist=[plugin_name])
            
            if hasattr(plugin_module, 'run'):
                # Simple plugin interface
                result = plugin_module.run(inputs)
                return {"success": True, **result}
            elif hasattr(plugin_module, 'process'):
                # Class-based plugin interface
                plugin_class = getattr(plugin_module, f"{plugin_name.title()}Plugin")
                plugin_instance = plugin_class()
                result = plugin_instance.process("execute", inputs)
                return {"success": True, **result}
            else:
                return {"success": False, "error": f"Plugin {plugin_name} has no callable interface"}
                
        except ImportError:
            logger.warning(f"Plugin {plugin_name} not found, using mock execution")
            return {
                "success": True,
                "mock": True,
                "plugin": plugin_name,
                "inputs_received": inputs,
                "message": f"Mock execution of {plugin_name} plugin"
            }
        except Exception as e:
            logger.error(f"Plugin {plugin_name} execution failed: {e}")
            return {"success": False, "error": str(e)}
    
    def get_templates(self) -> List[Dict]:
        """Get available Firelane templates"""
        templates = []
        try:
            for file_path in self.templates_dir.glob("*.json"):
                with open(file_path, 'r') as f:
                    template = json.load(f)
                    templates.append(template)
        except Exception as e:
            logger.error(f"Error loading templates: {e}")
        return templates
    
    def validate_firelane(self, firelane_data: Dict) -> Dict:
        """Validate Firelane structure and dependencies"""
        errors = []
        warnings = []
        
        try:
            # Check required fields
            required_fields = ["name", "steps"]
            for field in required_fields:
                if field not in firelane_data:
                    errors.append(f"Missing required field: {field}")
            
            # Validate steps
            steps = firelane_data.get("steps", [])
            if not steps:
                warnings.append("Firelane has no steps")
            
            plugin_names = set(self.available_plugins.keys())
            
            for i, step in enumerate(steps):
                step_id = step.get("id", f"step_{i}")
                
                # Check plugin exists
                plugin = step.get("plugin")
                if plugin and plugin not in plugin_names:
                    errors.append(f"Step {step_id}: Plugin '{plugin}' not found")
                
                # Check connections
                connections = step.get("connections", [])
                step_ids = {s.get("id") for s in steps}
                for conn in connections:
                    if conn not in step_ids:
                        errors.append(f"Step {step_id}: Invalid connection to '{conn}'")
            
            return {
                "valid": len(errors) == 0,
                "errors": errors,
                "warnings": warnings
            }
            
        except Exception as e:
            return {
                "valid": False,
                "errors": [f"Validation error: {str(e)}"],
                "warnings": []
            }

# Global manager instance
_firelane_manager = None

def get_firelane_manager() -> FirelaneManager:
    """Get or create Firelane manager instance"""
    global _firelane_manager
    if _firelane_manager is None:
        _firelane_manager = FirelaneManager()
    return _firelane_manager
