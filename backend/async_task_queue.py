#!/usr/bin/env python3
"""
CAT CHAT Async Processing & Queue System
Purpose: Handle heavy operations without blocking UI
Priority 2.4: Async Processing & Queue System Implementation
"""

import asyncio
import json
import logging
import time
import threading
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
from queue import Queue, PriorityQueue
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import uuid

logger = logging.getLogger(__name__)

class TaskPriority(Enum):
    """Task priority levels"""
    CRITICAL = 1    # User-facing chat responses
    HIGH = 2        # Real-time features
    NORMAL = 3      # Background processing
    LOW = 4         # Maintenance tasks
    BULK = 5        # Batch operations

class TaskStatus(Enum):
    """Task execution status"""
    PENDING = "pending"
    RUNNING = "running" 
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class Task:
    """Task definition for queue processing"""
    id: str
    task_type: str
    priority: TaskPriority
    payload: Dict[str, Any]
    created_at: float
    execute_at: Optional[float] = None  # For scheduled tasks
    max_retries: int = 3
    timeout_seconds: int = 300
    callback_url: Optional[str] = None
    user_id: str = "default"
    
    def __lt__(self, other):
        """For priority queue ordering"""
        if self.priority.value != other.priority.value:
            return self.priority.value < other.priority.value
        return self.created_at < other.created_at

@dataclass
class TaskResult:
    """Task execution result"""
    task_id: str
    status: TaskStatus
    result: Dict[str, Any]
    error: Optional[str] = None
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    execution_time: Optional[float] = None
    retry_count: int = 0

class AsyncTaskQueue:
    """Async task queue with priority and scheduling support"""
    
    def __init__(self, max_workers: int = 4, max_concurrent_tasks: int = 10):
        self.max_workers = max_workers
        self.max_concurrent_tasks = max_concurrent_tasks
        
        # Queues
        self.task_queue = PriorityQueue()
        self.scheduled_tasks = []  # For future execution
        self.running_tasks: Dict[str, Task] = {}
        self.completed_tasks: Dict[str, TaskResult] = {}
        
        # Threading
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.process_executor = ProcessPoolExecutor(max_workers=2)  # For CPU-intensive tasks
        self.scheduler_thread = None
        self.worker_threads = []
        self.running = False
        self.shutdown_event = threading.Event()
        
        # Task handlers registry
        self.task_handlers: Dict[str, Callable] = {}
        
        # Statistics
        self.stats = {
            'tasks_processed': 0,
            'tasks_failed': 0,
            'average_execution_time': 0,
            'queue_size': 0,
            'active_workers': 0
        }
        
        logger.info(f"🚀 AsyncTaskQueue initialized with {max_workers} workers")
    
    def register_handler(self, task_type: str, handler: Callable):
        """Register a task handler function"""
        self.task_handlers[task_type] = handler
        logger.info(f"✅ Registered handler for task type: {task_type}")
    
    def start(self):
        """Start the queue processing system"""
        if self.running:
            return
        
        self.running = True
        self.shutdown_event.clear()
        
        # Start scheduler thread for delayed tasks
        self.scheduler_thread = threading.Thread(target=self._scheduler_loop, daemon=True)
        self.scheduler_thread.start()
        
        # Start worker threads
        for i in range(self.max_workers):
            worker = threading.Thread(target=self._worker_loop, daemon=True, name=f"TaskWorker-{i}")
            worker.start()
            self.worker_threads.append(worker)
        
        logger.info(f"🚀 AsyncTaskQueue started with {self.max_workers} workers")
    
    def stop(self, timeout: int = 30):
        """Stop the queue processing system"""
        if not self.running:
            return
        
        logger.info("🛑 Shutting down AsyncTaskQueue...")
        self.running = False
        self.shutdown_event.set()
        
        # Wait for workers to finish current tasks
        for worker in self.worker_threads:
            worker.join(timeout=timeout)
        
        # Shutdown executors
        self.executor.shutdown(wait=True)
        self.process_executor.shutdown(wait=True)
        
        logger.info("✅ AsyncTaskQueue shutdown complete")
    
    def submit_task(self, task_type: str, payload: Dict[str, Any], 
                   priority: TaskPriority = TaskPriority.NORMAL,
                   schedule_at: Optional[datetime] = None,
                   user_id: str = "default",
                   max_retries: int = 3,
                   timeout_seconds: int = 300) -> str:
        """Submit a task for processing"""
        
        task_id = str(uuid.uuid4())
        execute_at = schedule_at.timestamp() if schedule_at else None
        
        task = Task(
            id=task_id,
            task_type=task_type,
            priority=priority,
            payload=payload,
            created_at=time.time(),
            execute_at=execute_at,
            max_retries=max_retries,
            timeout_seconds=timeout_seconds,
            user_id=user_id
        )
        
        if schedule_at and schedule_at > datetime.now():
            # Schedule for future execution
            self.scheduled_tasks.append(task)
            self.scheduled_tasks.sort(key=lambda t: t.execute_at or 0)
            logger.info(f"📅 Scheduled task {task_id} for {schedule_at}")
        else:
            # Queue for immediate processing
            self.task_queue.put(task)
            logger.info(f"🎯 Queued task {task_id} with priority {priority.name}")
        
        return task_id
    
    def get_task_status(self, task_id: str) -> Optional[TaskResult]:
        """Get task execution status and results"""
        if task_id in self.completed_tasks:
            return self.completed_tasks[task_id]
        elif task_id in self.running_tasks:
            return TaskResult(
                task_id=task_id,
                status=TaskStatus.RUNNING,
                result={}
            )
        else:
            # Check if still in queue
            return TaskResult(
                task_id=task_id,
                status=TaskStatus.PENDING,
                result={}
            )
    
    def cancel_task(self, task_id: str) -> bool:
        """Cancel a pending task"""
        # Remove from scheduled tasks
        self.scheduled_tasks = [t for t in self.scheduled_tasks if t.id != task_id]
        
        # Can't cancel running tasks easily, but mark as cancelled
        if task_id in self.running_tasks:
            logger.warning(f"⚠️ Cannot cancel running task {task_id}")
            return False
        
        # Remove from completed if exists
        if task_id in self.completed_tasks:
            self.completed_tasks[task_id].status = TaskStatus.CANCELLED
        
        logger.info(f"❌ Cancelled task {task_id}")
        return True
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get current queue statistics"""
        return {
            'queue_size': self.task_queue.qsize(),
            'running_tasks': len(self.running_tasks),
            'scheduled_tasks': len(self.scheduled_tasks),
            'completed_tasks': len(self.completed_tasks),
            'active_workers': len([t for t in self.worker_threads if t.is_alive()]),
            'total_processed': self.stats['tasks_processed'],
            'total_failed': self.stats['tasks_failed'],
            'average_execution_time': self.stats['average_execution_time'],
            'queue_running': self.running
        }
    
    def _scheduler_loop(self):
        """Background thread for processing scheduled tasks"""
        while self.running:
            try:
                current_time = time.time()
                
                # Check for tasks ready to execute
                ready_tasks = [
                    t for t in self.scheduled_tasks 
                    if t.execute_at and t.execute_at <= current_time
                ]
                
                # Move ready tasks to main queue
                for task in ready_tasks:
                    self.task_queue.put(task)
                    self.scheduled_tasks.remove(task)
                    logger.info(f"⏰ Moved scheduled task {task.id} to execution queue")
                
                # Sleep before next check
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"Scheduler loop error: {e}")
                time.sleep(5)
    
    def _worker_loop(self):
        """Worker thread for processing tasks"""
        while self.running:
            try:
                # Get next task with timeout
                try:
                    task = self.task_queue.get(timeout=1)
                except:
                    continue  # Timeout, check if still running
                
                if not self.running:
                    break
                
                # Check concurrent task limit
                if len(self.running_tasks) >= self.max_concurrent_tasks:
                    # Put task back and wait
                    self.task_queue.put(task)
                    time.sleep(0.1)
                    continue
                
                # Execute task
                self._execute_task(task)
                
            except Exception as e:
                logger.error(f"Worker loop error: {e}")
                time.sleep(1)
    
    def _execute_task(self, task: Task):
        """Execute a single task"""
        task_id = task.id
        started_at = time.time()
        
        # Mark as running
        self.running_tasks[task_id] = task
        
        try:
            # Get task handler
            if task.task_type not in self.task_handlers:
                raise ValueError(f"No handler registered for task type: {task.task_type}")
            
            handler = self.task_handlers[task.task_type]
            
            # Execute with timeout
            if task.task_type in ['heavy_computation', 'batch_processing']:
                # Use process executor for CPU-intensive tasks
                future = self.process_executor.submit(handler, task.payload)
                result = future.result(timeout=task.timeout_seconds)
            else:
                # Use thread executor for I/O tasks
                future = self.executor.submit(handler, task.payload)
                result = future.result(timeout=task.timeout_seconds)
            
            # Task completed successfully
            completed_at = time.time()
            execution_time = completed_at - started_at
            
            task_result = TaskResult(
                task_id=task_id,
                status=TaskStatus.COMPLETED,
                result=result,
                started_at=started_at,
                completed_at=completed_at,
                execution_time=execution_time
            )
            
            # Update statistics
            self.stats['tasks_processed'] += 1
            if self.stats['average_execution_time'] == 0:
                self.stats['average_execution_time'] = execution_time
            else:
                self.stats['average_execution_time'] = (
                    self.stats['average_execution_time'] * 0.9 + execution_time * 0.1
                )
            
            logger.info(f"✅ Task {task_id} completed in {execution_time:.2f}s")
            
        except Exception as e:
            # Task failed
            task_result = TaskResult(
                task_id=task_id,
                status=TaskStatus.FAILED,
                result={},
                error=str(e),
                started_at=started_at,
                completed_at=time.time()
            )
            
            self.stats['tasks_failed'] += 1
            logger.error(f"❌ Task {task_id} failed: {e}")
            
            # Retry logic
            if task_result.retry_count < task.max_retries:
                task_result.retry_count += 1
                # Re-queue with lower priority
                retry_task = Task(
                    id=task_id,
                    task_type=task.task_type,
                    priority=TaskPriority.LOW,
                    payload=task.payload,
                    created_at=time.time(),
                    max_retries=task.max_retries,
                    user_id=task.user_id
                )
                self.task_queue.put(retry_task)
                logger.info(f"🔄 Retrying task {task_id} (attempt {task_result.retry_count})")
        
        finally:
            # Clean up
            if task_id in self.running_tasks:
                del self.running_tasks[task_id]
            
            # Store result
            self.completed_tasks[task_id] = task_result
            
            # Cleanup old completed tasks (keep last 1000)
            if len(self.completed_tasks) > 1000:
                oldest_tasks = sorted(
                    self.completed_tasks.items(),
                    key=lambda x: x[1].completed_at or 0
                )
                for old_task_id, _ in oldest_tasks[:-1000]:
                    del self.completed_tasks[old_task_id]


# === TASK HANDLERS FOR CAT CHAT ===

def handle_memory_consolidation(payload: Dict) -> Dict:
    """Handle memory consolidation task"""
    try:
        from services.memory_service import get_memory_service
        memory_service = get_memory_service(payload.get('user_id', 'default'))
        
        result = memory_service.perform_memory_consolidation()
        return {
            'status': 'success',
            'consolidation_result': result,
            'processed_at': time.time()
        }
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e)
        }

def handle_plugin_execution(payload: Dict) -> Dict:
    """Handle plugin execution task"""
    try:
        from plugin_router import run_plugin
        plugin_id = payload.get('plugin_id')
        plugin_payload = payload.get('plugin_payload', {})
        
        result = run_plugin(plugin_id, plugin_payload)
        return {
            'status': 'success',
            'plugin_result': result,
            'processed_at': time.time()
        }
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e)
        }

def handle_bulk_memory_processing(payload: Dict) -> Dict:
    """Handle bulk memory processing task"""
    try:
        from services.memory_service import get_memory_service
        memory_service = get_memory_service(payload.get('user_id', 'default'))
        
        conversations = payload.get('conversations', [])
        results = []
        
        for conv in conversations:
            result = memory_service.add_conversation_turn(
                user_message=conv.get('user_message', ''),
                ai_response=conv.get('ai_response', ''),
                user_id=conv.get('user_id', 'default'),
                persona_id=conv.get('persona_id', 'default'),
                metadata=conv.get('metadata', {})
            )
            results.append(result)
        
        return {
            'status': 'success',
            'processed_count': len(results),
            'results': results,
            'processed_at': time.time()
        }
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e)
        }

def handle_theme_generation(payload: Dict) -> Dict:
    """Handle theme generation task"""
    try:
        # Placeholder for theme generation logic
        theme_name = payload.get('theme_name', 'Custom Theme')
        colors = payload.get('colors', {})
        
        # Generate theme JSON
        theme = {
            'id': theme_name.lower().replace(' ', '_'),
            'name': theme_name,
            'colors': colors,
            'generated_at': time.time(),
            'status': 'generated'
        }
        
        return {
            'status': 'success',
            'theme': theme,
            'processed_at': time.time()
        }
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e)
        }

def handle_backup_creation(payload: Dict) -> Dict:
    """Handle backup creation task"""
    try:
        from services.memory_service import get_memory_service
        
        user_id = payload.get('user_id', 'default')
        backup_path = Path(payload.get('backup_path', f'backups/backup_{user_id}_{int(time.time())}.json'))
        password = payload.get('password')
        
        memory_service = get_memory_service(user_id)
        success = memory_service.export_backup(backup_path, password)
        
        return {
            'status': 'success' if success else 'failed',
            'backup_path': str(backup_path),
            'processed_at': time.time()
        }
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e)
        }

# === GLOBAL TASK QUEUE INSTANCE ===

# Global task queue instance
_task_queue = None

def get_task_queue() -> AsyncTaskQueue:
    """Get or create global task queue instance"""
    global _task_queue
    
    if _task_queue is None:
        _task_queue = AsyncTaskQueue(max_workers=4, max_concurrent_tasks=10)
        
        # Register default handlers
        _task_queue.register_handler('memory_consolidation', handle_memory_consolidation)
        _task_queue.register_handler('plugin_execution', handle_plugin_execution)
        _task_queue.register_handler('bulk_memory_processing', handle_bulk_memory_processing)
        _task_queue.register_handler('theme_generation', handle_theme_generation)
        _task_queue.register_handler('backup_creation', handle_backup_creation)
        
        # Start the queue
        _task_queue.start()
        
        logger.info("✅ Global task queue initialized and started")
    
    return _task_queue

def shutdown_task_queue():
    """Shutdown global task queue"""
    global _task_queue
    if _task_queue:
        _task_queue.stop()
        _task_queue = None
        logger.info("✅ Global task queue shutdown")

# === INTEGRATION HELPERS ===

def submit_async_task(task_type: str, payload: Dict, priority: str = "normal", user_id: str = "default") -> str:
    """Helper function to submit tasks to the queue"""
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
    
    return queue.submit_task(
        task_type=task_type,
        payload=payload,
        priority=priority_enum,
        user_id=user_id
    )

def get_async_task_result(task_id: str) -> Optional[Dict]:
    """Helper function to get task results"""
    queue = get_task_queue()
    result = queue.get_task_status(task_id)
    
    if result:
        return {
            'task_id': result.task_id,
            'status': result.status.value,
            'result': result.result,
            'error': result.error,
            'execution_time': result.execution_time,
            'completed_at': result.completed_at
        }
    
    return None

if __name__ == "__main__":
    # Test the task queue
    import time
    
    def test_handler(payload):
        time.sleep(2)  # Simulate work
        return {'message': f"Processed: {payload.get('data', 'no data')}"}
    
    # Create and start queue
    queue = AsyncTaskQueue(max_workers=2)
    queue.register_handler('test_task', test_handler)
    queue.start()
    
    # Submit test tasks
    task1 = queue.submit_task('test_task', {'data': 'first task'}, TaskPriority.HIGH)
    task2 = queue.submit_task('test_task', {'data': 'second task'}, TaskPriority.NORMAL)
    
    print(f"Submitted tasks: {task1}, {task2}")
    
    # Check status
    time.sleep(1)
    print(f"Queue stats: {queue.get_queue_stats()}")
    
    # Wait for completion
    time.sleep(3)
    print(f"Task 1 result: {queue.get_task_status(task1)}")
    print(f"Task 2 result: {queue.get_task_status(task2)}")
    
    # Shutdown
    queue.stop()
