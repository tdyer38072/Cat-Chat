#!/usr/bin/env python3
"""
CAT CHAT Behavior Daemon
Purpose: Manages autonomous behaviors, triggers, and scheduled actions
"""

import threading
import time
import logging
import json
from pathlib import Path
from typing import Dict, Any, List, Callable, Optional
from datetime import datetime, timedelta
import random

logger = logging.getLogger(__name__)

class BehaviorDaemon:
    """Daemon for managing autonomous behaviors and triggers"""
    
    def __init__(self, memory_manager=None, plugin_loader=None):
        self.memory_manager = memory_manager
        self.plugin_loader = plugin_loader
        self.running = False
        self.thread = None
        self.behaviors = {}
        self.triggers = {}
        self.scheduled_behaviors = []
        self.behavior_history = []
        self.config = self._load_config()
        
        # Statistics
        self.stats = {
            'behaviors_executed': 0,
            'triggers_fired': 0,
            'errors': 0,
            'start_time': None
        }
        
        # Register default behaviors
        self._register_default_behaviors()
        
        logger.info("Behavior Daemon initialized")
    
    def _load_config(self) -> Dict:
        """Load daemon configuration"""
        config_file = Path('bots_config/daemon_traits.json')
        default_config = {
            'enabled': True,
            'check_interval': 60,  # seconds
            'max_history': 1000,
            'behaviors': {
                'greeting': {
                    'enabled': True,
                    'schedule': 'daily',
                    'time': '09:00'
                },
                'memory_cleanup': {
                    'enabled': True,
                    'schedule': 'weekly',
                    'day': 'sunday',
                    'time': '03:00'
                },
                'plugin_health': {
                    'enabled': True,
                    'schedule': 'hourly'
                }
            },
            'triggers': {
                'memory_full': {
                    'condition': 'memory_entries > 9000',
                    'action': 'cleanup_memory'
                },
                'idle_timeout': {
                    'condition': 'idle_time > 3600',
                    'action': 'enter_sleep_mode'
                }
            }
        }
        
        try:
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # Merge with defaults
                    default_config.update(loaded_config)
                    logger.info(f"Loaded daemon config from {config_file}")
            else:
                # Create config directory if needed
                config_file.parent.mkdir(exist_ok=True)
                # Save default config
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(default_config, f, indent=2)
                logger.info(f"Created default daemon config at {config_file}")
                
        except Exception as e:
            logger.error(f"Failed to load daemon config: {e}")
        
        return default_config
    
    def _register_default_behaviors(self):
        """Register default system behaviors"""
        # Core behaviors
        self.register_behavior('memory_cleanup', self._behavior_memory_cleanup)
        self.register_behavior('plugin_health', self._behavior_plugin_health)
        self.register_behavior('system_status', self._behavior_system_status)
        self.register_behavior('greeting', self._behavior_greeting)
        self.register_behavior('enter_sleep_mode', self._behavior_sleep_mode)
        
        # Triggers
        self.register_trigger('memory_full', self._trigger_memory_full)
        self.register_trigger('idle_timeout', self._trigger_idle_timeout)
        self.register_trigger('error_threshold', self._trigger_error_threshold)
        
        logger.debug(f"Registered {len(self.behaviors)} behaviors and {len(self.triggers)} triggers")
    
    def register_behavior(self, name: str, handler: Callable):
        """Register a new behavior"""
        self.behaviors[name] = {
            'handler': handler,
            'last_executed': None,
            'execution_count': 0
        }
        logger.debug(f"Registered behavior: {name}")
    
    def register_trigger(self, name: str, condition: Callable):
        """Register a new trigger"""
        self.triggers[name] = {
            'condition': condition,
            'last_checked': None,
            'fire_count': 0
        }
        logger.debug(f"Registered trigger: {name}")
    
    def start(self):
        """Start the behavior daemon"""
        if self.running:
            logger.warning("Behavior daemon already running")
            return
        
        self.running = True
        self.stats['start_time'] = time.time()
        self.thread = threading.Thread(target=self._daemon_loop, daemon=True)
        self.thread.start()
        logger.info("Behavior daemon started")
    
    def stop(self):
        """Stop the behavior daemon"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info("Behavior daemon stopped")
    
    def _daemon_loop(self):
        """Main daemon loop"""
        logger.info("Behavior daemon loop started")
        last_check = time.time()
        
        while self.running:
            try:
                current_time = time.time()
                
                # Check scheduled behaviors
                if current_time - last_check >= self.config['check_interval']:
                    self._check_scheduled_behaviors()
                    last_check = current_time
                
                # Check triggers
                self._check_triggers()
                
                # Process any pending behaviors
                self._process_pending_behaviors()
                
                # Sleep briefly
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"Daemon loop error: {e}")
                self.stats['errors'] += 1
                time.sleep(5)
        
        logger.info("Behavior daemon loop ended")
    
    def _check_scheduled_behaviors(self):
        """Check and execute scheduled behaviors"""
        current_time = datetime.now()
        
        for behavior_name, behavior_config in self.config.get('behaviors', {}).items():
            if not behavior_config.get('enabled', True):
                continue
            
            try:
                should_execute = False
                schedule = behavior_config.get('schedule')
                
                if schedule == 'hourly':
                    # Execute at the start of each hour
                    if current_time.minute == 0:
                        should_execute = True
                
                elif schedule == 'daily':
                    # Execute at specified time
                    target_time = behavior_config.get('time', '00:00')
                    if current_time.strftime('%H:%M') == target_time:
                        should_execute = True
                
                elif schedule == 'weekly':
                    # Execute on specified day and time
                    target_day = behavior_config.get('day', 'monday').lower()
                    target_time = behavior_config.get('time', '00:00')
                    
                    if (current_time.strftime('%A').lower() == target_day and
                        current_time.strftime('%H:%M') == target_time):
                        should_execute = True
                
                if should_execute:
                    self.execute_behavior(behavior_name)
                    
            except Exception as e:
                logger.error(f"Error checking scheduled behavior {behavior_name}: {e}")
    
    def _check_triggers(self):
        """Check all triggers"""
        for trigger_name, trigger_info in self.triggers.items():
            try:
                condition_func = trigger_info['condition']
                
                # Check if trigger condition is met
                if condition_func():
                    # Find associated action in config
                    trigger_config = self.config.get('triggers', {}).get(trigger_name, {})
                    action = trigger_config.get('action')
                    
                    if action:
                        logger.info(f"Trigger {trigger_name} fired, executing {action}")
                        self.execute_behavior(action)
                        trigger_info['fire_count'] += 1
                        self.stats['triggers_fired'] += 1
                
                trigger_info['last_checked'] = time.time()
                
            except Exception as e:
                logger.error(f"Error checking trigger {trigger_name}: {e}")
    
    def _process_pending_behaviors(self):
        """Process any pending scheduled behaviors"""
        current_time = time.time()
        
        # Process scheduled behaviors
        pending = [b for b in self.scheduled_behaviors if b['execute_at'] <= current_time]
        
        for behavior in pending:
            try:
                self.execute_behavior(behavior['name'], behavior.get('data'))
                self.scheduled_behaviors.remove(behavior)
            except Exception as e:
                logger.error(f"Error executing scheduled behavior: {e}")
    
    def execute_behavior(self, name: str, data: Dict = None):
        """Execute a specific behavior"""
        if name not in self.behaviors:
            logger.warning(f"Unknown behavior: {name}")
            return False
        
        try:
            behavior_info = self.behaviors[name]
            handler = behavior_info['handler']
            
            logger.debug(f"Executing behavior: {name}")
            result = handler(data or {})
            
            # Update statistics
            behavior_info['last_executed'] = time.time()
            behavior_info['execution_count'] += 1
            self.stats['behaviors_executed'] += 1
            
            # Log to history
            self._log_behavior(name, result)
            
            return result
            
        except Exception as e:
            logger.error(f"Error executing behavior {name}: {e}")
            self.stats['errors'] += 1
            return False
    
    def schedule_behavior(self, name: str, delay_seconds: float, data: Dict = None):
        """Schedule a behavior for future execution"""
        execute_at = time.time() + delay_seconds
        
        self.scheduled_behaviors.append({
            'name': name,
            'data': data,
            'execute_at': execute_at
        })
        
        # Sort by execution time
        self.scheduled_behaviors.sort(key=lambda x: x['execute_at'])
        
        logger.info(f"Scheduled behavior {name} for {datetime.fromtimestamp(execute_at)}")
    
    def _log_behavior(self, name: str, result: Any):
        """Log behavior execution to history"""
        entry = {
            'name': name,
            'timestamp': time.time(),
            'result': result
        }
        
        self.behavior_history.append(entry)
        
        # Trim history if needed
        max_history = self.config.get('max_history', 1000)
        if len(self.behavior_history) > max_history:
            self.behavior_history = self.behavior_history[-max_history:]
    
    # Default behavior implementations
    
    def _behavior_memory_cleanup(self, data: Dict) -> Dict:
        """Clean up old memory entries"""
        if not self.memory_manager:
            return {'status': 'no_memory_manager'}
        
        try:
            days = data.get('days', 30)
            removed = self.memory_manager.cleanup_old_entries(days)
            
            logger.info(f"Memory cleanup removed {removed} old entries")
            return {
                'status': 'success',
                'removed': removed,
                'days': days
            }
        except Exception as e:
            logger.error(f"Memory cleanup failed: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def _behavior_plugin_health(self, data: Dict) -> Dict:
        """Check health of all plugins"""
        if not self.plugin_loader:
            return {'status': 'no_plugin_loader'}
        
        try:
            health_report = {}
            
            for plugin_name, plugin in self.plugin_loader.plugins.items():
                try:
                    # Check if plugin has health check method
                    if hasattr(plugin, 'health_check'):
                        health = plugin.health_check()
                    else:
                        health = {'status': 'no_health_check'}
                    
                    health_report[plugin_name] = health
                    
                except Exception as e:
                    health_report[plugin_name] = {
                        'status': 'error',
                        'error': str(e)
                    }
            
            return {
                'status': 'success',
                'plugins': health_report,
                'total': len(health_report)
            }
        except Exception as e:
            logger.error(f"Plugin health check failed: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def _behavior_system_status(self, data: Dict) -> Dict:
        """Get overall system status"""
        try:
            status = {
                'daemon': {
                    'running': self.running,
                    'uptime': time.time() - self.stats['start_time'] if self.stats['start_time'] else 0,
                    'behaviors_executed': self.stats['behaviors_executed'],
                    'triggers_fired': self.stats['triggers_fired'],
                    'errors': self.stats['errors']
                }
            }
            
            # Add memory status if available
            if self.memory_manager:
                memory_stats = self.memory_manager.get_stats()
                status['memory'] = memory_stats
            
            # Add plugin status if available
            if self.plugin_loader:
                status['plugins'] = {
                    'loaded': len(self.plugin_loader.plugins),
                    'enabled': len([p for p in self.plugin_loader.plugins.values() 
                                  if getattr(p, 'enabled', True)])
                }
            
            return status
            
        except Exception as e:
            logger.error(f"System status check failed: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def _behavior_greeting(self, data: Dict) -> Dict:
        """Send a greeting message"""
        greetings = [
            "Good morning! CAT CHAT is ready to assist you.",
            "Hello! How can I help you today?",
            "Welcome back! CAT CHAT is online and ready.",
            "Greetings! All systems operational."
        ]
        
        message = random.choice(greetings)
        
        # Store in memory if available
        if self.memory_manager:
            self.memory_manager.add_entry({
                'type': 'system_message',
                'message': message,
                'behavior': 'greeting'
            })
        
        logger.info(f"Greeting sent: {message}")
        return {'status': 'success', 'message': message}
    
    def _behavior_sleep_mode(self, data: Dict) -> Dict:
        """Enter sleep/idle mode"""
        try:
            # Save memory
            if self.memory_manager:
                self.memory_manager.save()
            
            # Reduce activity
            self.config['check_interval'] = 300  # 5 minutes
            
            logger.info("Entered sleep mode")
            return {'status': 'success', 'mode': 'sleep'}
            
        except Exception as e:
            logger.error(f"Failed to enter sleep mode: {e}")
            return {'status': 'error', 'error': str(e)}
    
    # Default trigger implementations
    
    def _trigger_memory_full(self) -> bool:
        """Check if memory is getting full"""
        if not self.memory_manager:
            return False
        
        try:
            stats = self.memory_manager.get_stats()
            total_entries = stats.get('total_entries', 0)
            max_entries = self.memory_manager.get_setting('max_entries', 10000)
            
            # Trigger if 90% full
            return total_entries > (max_entries * 0.9)
        except AttributeError as e:
            logger.debug(f"Memory manager missing method for memory_full trigger: {e}")
            return False
        except Exception as e:
            logger.error(f"Error in memory_full trigger: {e}")
            return False
    
    def _trigger_idle_timeout(self) -> bool:
        """Check for idle timeout"""
        if not self.memory_manager:
            return False
        
        try:
            # Check last activity from stats property or method
            if hasattr(self.memory_manager, 'stats'):
                stats = self.memory_manager.stats
                if isinstance(stats, dict):
                    last_activity = stats.get('last_activity', time.time())
                else:
                    last_activity = time.time()
            else:
                last_activity = time.time()
            
            idle_time = time.time() - last_activity
            
            # Trigger if idle for more than configured time
            threshold = self.config.get('idle_threshold', 3600)  # 1 hour default
            return idle_time > threshold
        except AttributeError as e:
            logger.debug(f"Memory manager missing stats for idle_timeout trigger: {e}")
            return False
        except Exception as e:
            logger.error(f"Error in idle_timeout trigger: {e}")
            return False
    
    def _trigger_error_threshold(self) -> bool:
        """Check if error threshold exceeded"""
        # Trigger if more than 10 errors in last hour
        error_threshold = 10
        return self.stats['errors'] > error_threshold
    
    @property
    def is_running(self) -> bool:
        """Check if daemon is running"""
        return self.running and self.thread and self.thread.is_alive()
    
    def get_status(self) -> Dict:
        """Get daemon status"""
        return {
            'running': self.is_running,
            'behaviors': list(self.behaviors.keys()),
            'triggers': list(self.triggers.keys()),
            'scheduled': len(self.scheduled_behaviors),
            'stats': self.stats.copy()
        }
