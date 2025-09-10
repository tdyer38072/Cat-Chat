#!/usr/bin/env python3
"""
CAT CHAT Resource Monitoring & Performance System
Purpose: Monitor system resources and optimize performance
Priority 2.6: Resource Management & Monitoring Implementation
"""

import psutil
import threading
import time
import logging
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from collections import deque
import os

logger = logging.getLogger(__name__)

@dataclass
class ResourceMetrics:
    """System resource metrics snapshot"""
    timestamp: float
    cpu_percent: float
    memory_percent: float
    memory_used: int
    memory_available: int
    disk_usage_percent: float
    disk_free: int
    network_bytes_sent: int
    network_bytes_recv: int
    process_count: int
    
    # Application specific metrics
    active_connections: int = 0
    queue_size: int = 0
    cache_hit_rate: float = 0.0
    response_time_avg: float = 0.0
    error_rate: float = 0.0

@dataclass
class PerformanceAlert:
    """Performance alert definition"""
    alert_id: str
    alert_type: str
    threshold: float
    current_value: float
    message: str
    severity: str  # 'low', 'medium', 'high', 'critical'
    timestamp: float
    resolved: bool = False

class ResourceMonitor:
    """System resource monitoring with alerts and optimization"""
    
    def __init__(self, monitoring_interval: int = 30, history_size: int = 1000):
        self.monitoring_interval = monitoring_interval
        self.history_size = history_size
        
        # Metrics storage
        self.metrics_history = deque(maxlen=history_size)
        self.current_metrics: Optional[ResourceMetrics] = None
        
        # Alert system
        self.alerts = []
        self.alert_thresholds = {
            'cpu_percent': 80.0,
            'memory_percent': 85.0,
            'disk_usage_percent': 90.0,
            'error_rate': 0.1,
            'response_time_avg': 5.0
        }
        
        # Monitoring control
        self.monitoring_active = False
        self.monitor_thread = None
        self.lock = threading.Lock()
        
        # Performance optimization
        self.optimization_enabled = True
        self.auto_cleanup_enabled = True
        
        # Network baseline
        self.network_baseline = self._get_network_baseline()
        
        logger.info("🔍 ResourceMonitor initialized")
    
    def start_monitoring(self):
        """Start resource monitoring"""
        if self.monitoring_active:
            return
        
        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitor_thread.start()
        
        logger.info("🚀 Resource monitoring started")
    
    def stop_monitoring(self):
        """Stop resource monitoring"""
        if not self.monitoring_active:
            return
        
        self.monitoring_active = False
        if self.monitor_thread and self.monitor_thread.is_alive():
            self.monitor_thread.join(timeout=10)
        
        logger.info("🛑 Resource monitoring stopped")
    
    def _get_network_baseline(self) -> Dict:
        """Get network baseline for delta calculations"""
        try:
            net_io = psutil.net_io_counters()
            return {
                'bytes_sent': net_io.bytes_sent,
                'bytes_recv': net_io.bytes_recv,
                'timestamp': time.time()
            }
        except:
            return {'bytes_sent': 0, 'bytes_recv': 0, 'timestamp': time.time()}
    
    def _monitoring_loop(self):
        """Main monitoring loop"""
        while self.monitoring_active:
            try:
                # Collect metrics
                metrics = self._collect_metrics()
                
                with self.lock:
                    self.current_metrics = metrics
                    self.metrics_history.append(metrics)
                
                # Check for alerts
                self._check_alerts(metrics)
                
                # Auto-optimization if enabled
                if self.optimization_enabled:
                    self._auto_optimize(metrics)
                
                # Sleep until next collection
                time.sleep(self.monitoring_interval)
                
            except Exception as e:
                logger.error(f"Monitoring loop error: {e}")
                time.sleep(5)
    
    def _collect_metrics(self) -> ResourceMetrics:
        """Collect current system metrics"""
        try:
            # System metrics
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # Network metrics (delta from baseline)
            net_io = psutil.net_io_counters()
            net_sent = net_io.bytes_sent - self.network_baseline['bytes_sent']
            net_recv = net_io.bytes_recv - self.network_baseline['bytes_recv']
            
            # Process count
            process_count = len(psutil.pids())
            
            # Application-specific metrics
            app_metrics = self._collect_app_metrics()
            
            metrics = ResourceMetrics(
                timestamp=time.time(),
                cpu_percent=cpu_percent,
                memory_percent=memory.percent,
                memory_used=memory.used,
                memory_available=memory.available,
                disk_usage_percent=disk.percent,
                disk_free=disk.free,
                network_bytes_sent=net_sent,
                network_bytes_recv=net_recv,
                process_count=process_count,
                **app_metrics
            )
            
            return metrics
            
        except Exception as e:
            logger.error(f"Failed to collect metrics: {e}")
            # Return empty metrics on error
            return ResourceMetrics(
                timestamp=time.time(),
                cpu_percent=0, memory_percent=0, memory_used=0,
                memory_available=0, disk_usage_percent=0, disk_free=0,
                network_bytes_sent=0, network_bytes_recv=0, process_count=0
            )
    
    def _collect_app_metrics(self) -> Dict:
        """Collect CAT CHAT specific metrics"""
        app_metrics = {
            'active_connections': 0,
            'queue_size': 0,
            'cache_hit_rate': 0.0,
            'response_time_avg': 0.0,
            'error_rate': 0.0
        }
        
        try:
            # Try to get queue metrics
            try:
                from async_task_queue import get_task_queue
                queue = get_task_queue()
                stats = queue.get_queue_stats()
                app_metrics['queue_size'] = stats.get('queue_size', 0)
                app_metrics['response_time_avg'] = stats.get('average_execution_time', 0.0)
                
                # Calculate error rate
                total_processed = stats.get('total_processed', 0)
                total_failed = stats.get('total_failed', 0)
                if total_processed > 0:
                    app_metrics['error_rate'] = total_failed / total_processed
            except:
                pass
            
            # Try to get memory service metrics
            try:
                from services.memory_service import get_memory_service
                memory_service = get_memory_service()
                if hasattr(memory_service, '_check_memory_health'):
                    health = memory_service._check_memory_health()
                    # Extract cache hit rate if available
                    if 'cache_hit_rate' in health:
                        app_metrics['cache_hit_rate'] = health['cache_hit_rate']
            except:
                pass
            
            # Count active connections (approximate)
            try:
                connections = psutil.net_connections()
                app_metrics['active_connections'] = len([
                    conn for conn in connections 
                    if conn.status == 'ESTABLISHED' and conn.laddr.port in [5000, 3000]
                ])
            except:
                pass
                
        except Exception as e:
            logger.error(f"Failed to collect app metrics: {e}")
        
        return app_metrics
    
    def _check_alerts(self, metrics: ResourceMetrics):
        """Check for performance alerts"""
        current_time = time.time()
        
        # Check each threshold
        alerts_to_check = [
            ('cpu_percent', metrics.cpu_percent, 'High CPU Usage'),
            ('memory_percent', metrics.memory_percent, 'High Memory Usage'),
            ('disk_usage_percent', metrics.disk_usage_percent, 'High Disk Usage'),
            ('error_rate', metrics.error_rate, 'High Error Rate'),
            ('response_time_avg', metrics.response_time_avg, 'Slow Response Times')
        ]
        
        for metric_name, current_value, alert_message in alerts_to_check:
            threshold = self.alert_thresholds.get(metric_name, 100.0)
            
            if current_value > threshold:
                # Determine severity
                if current_value > threshold * 1.2:
                    severity = 'critical'
                elif current_value > threshold * 1.1:
                    severity = 'high'
                else:
                    severity = 'medium'
                
                # Create alert
                alert = PerformanceAlert(
                    alert_id=f"{metric_name}_{int(current_time)}",
                    alert_type=metric_name,
                    threshold=threshold,
                    current_value=current_value,
                    message=f"{alert_message}: {current_value:.1f}% (threshold: {threshold:.1f}%)",
                    severity=severity,
                    timestamp=current_time
                )
                
                # Check if this is a new alert (not duplicate)
                existing_alert = self._find_active_alert(metric_name)
                if not existing_alert:
                    self.alerts.append(alert)
                    logger.warning(f"🚨 {severity.upper()} ALERT: {alert.message}")
                    
                    # Trigger optimization for critical alerts
                    if severity == 'critical' and self.optimization_enabled:
                        self._emergency_optimization(metrics)
            else:
                # Check if we need to resolve existing alerts
                existing_alert = self._find_active_alert(metric_name)
                if existing_alert and current_value < threshold * 0.9:  # 10% below threshold
                    existing_alert.resolved = True
                    logger.info(f"✅ RESOLVED: {existing_alert.message}")
    
    def _find_active_alert(self, alert_type: str) -> Optional[PerformanceAlert]:
        """Find active alert of given type"""
        for alert in reversed(self.alerts):
            if alert.alert_type == alert_type and not alert.resolved:
                return alert
        return None
    
    def _auto_optimize(self, metrics: ResourceMetrics):
        """Automatic performance optimization"""
        try:
            # Memory optimization
            if metrics.memory_percent > 70:
                self._optimize_memory()
            
            # Disk cleanup
            if metrics.disk_usage_percent > 80 and self.auto_cleanup_enabled:
                self._cleanup_disk()
            
            # Queue optimization
            if metrics.queue_size > 100:
                self._optimize_queue()
                
        except Exception as e:
            logger.error(f"Auto-optimization error: {e}")
    
    def _emergency_optimization(self, metrics: ResourceMetrics):
        """Emergency optimization for critical alerts"""
        logger.warning("🚨 Triggering emergency optimization")
        
        try:
            # Clear caches aggressively
            self._clear_all_caches()
            
            # Force garbage collection
            import gc
            gc.collect()
            
            # Reduce queue workers if CPU is high
            if metrics.cpu_percent > 90:
                self._reduce_queue_workers()
            
            # Emergency disk cleanup
            if metrics.disk_usage_percent > 95:
                self._emergency_disk_cleanup()
                
        except Exception as e:
            logger.error(f"Emergency optimization error: {e}")
    
    def _optimize_memory(self):
        """Optimize memory usage"""
        try:
            # Clear application caches
            try:
                from optimized_database import get_database_manager
                db_manager = get_database_manager()
                db_manager._clear_cache()
                logger.info("🧹 Cleared database cache")
            except:
                pass
            
            # Clear memory service cache
            try:
                from services.memory_service import get_memory_service
                memory_service = get_memory_service()
                if hasattr(memory_service, '_clear_cache'):
                    memory_service._clear_cache()
                    logger.info("🧹 Cleared memory service cache")
            except:
                pass
                
        except Exception as e:
            logger.error(f"Memory optimization error: {e}")
    
    def _cleanup_disk(self):
        """Clean up disk space"""
        try:
            cleaned_bytes = 0
            
            # Clean log files older than 7 days
            log_dir = Path("logs")
            if log_dir.exists():
                cutoff_time = time.time() - (7 * 24 * 3600)
                for log_file in log_dir.glob("*.log*"):
                    if log_file.stat().st_mtime < cutoff_time:
                        size = log_file.stat().st_size
                        log_file.unlink()
                        cleaned_bytes += size
            
            # Clean temp files
            temp_dir = Path("temp")
            if temp_dir.exists():
                for temp_file in temp_dir.glob("*"):
                    if temp_file.is_file():
                        size = temp_file.stat().st_size
                        temp_file.unlink()
                        cleaned_bytes += size
            
            if cleaned_bytes > 0:
                logger.info(f"🧹 Cleaned up {cleaned_bytes / 1024 / 1024:.1f} MB of disk space")
                
        except Exception as e:
            logger.error(f"Disk cleanup error: {e}")
    
    def _optimize_queue(self):
        """Optimize task queue performance"""
        try:
            from async_task_queue import get_task_queue
            queue = get_task_queue()
            
            # Get current stats
            stats = queue.get_queue_stats()
            
            # If queue is very large, increase workers temporarily
            if stats.get('queue_size', 0) > 200:
                logger.info("📈 Queue optimization: Large queue detected")
                # Note: Worker adjustment would require queue modification
                
        except Exception as e:
            logger.error(f"Queue optimization error: {e}")
    
    def _clear_all_caches(self):
        """Clear all application caches"""
        try:
            # Database cache
            try:
                from optimized_database import get_database_manager
                db_manager = get_database_manager()
                db_manager._clear_cache()
            except:
                pass
            
            # Memory service cache
            try:
                from services.memory_service import get_memory_service
                memory_service = get_memory_service()
                if hasattr(memory_service, '_clear_cache'):
                    memory_service._clear_cache()
            except:
                pass
            
            logger.info("🧹 Emergency cache clear completed")
            
        except Exception as e:
            logger.error(f"Cache clear error: {e}")
    
    def _reduce_queue_workers(self):
        """Reduce queue workers to save CPU"""
        try:
            # This would require modification to the task queue
            # For now, just log the action
            logger.warning("⚠️ High CPU detected - consider reducing queue workers")
        except Exception as e:
            logger.error(f"Worker reduction error: {e}")
    
    def _emergency_disk_cleanup(self):
        """Emergency disk cleanup"""
        try:
            cleaned_bytes = 0
            
            # Clean all log files except current
            log_dir = Path("logs")
            if log_dir.exists():
                current_log = "cat_chat.log"
                for log_file in log_dir.glob("*.log*"):
                    if log_file.name != current_log:
                        size = log_file.stat().st_size
                        log_file.unlink()
                        cleaned_bytes += size
            
            # Clean old database backups
            backup_dirs = [Path("backups"), Path("data/backups")]
            for backup_dir in backup_dirs:
                if backup_dir.exists():
                    # Keep only 3 most recent backups
                    backups = sorted(
                        backup_dir.glob("*.json"),
                        key=lambda f: f.stat().st_mtime,
                        reverse=True
                    )
                    for old_backup in backups[3:]:
                        size = old_backup.stat().st_size
                        old_backup.unlink()
                        cleaned_bytes += size
            
            logger.warning(f"🚨 Emergency cleanup: freed {cleaned_bytes / 1024 / 1024:.1f} MB")
            
        except Exception as e:
            logger.error(f"Emergency cleanup error: {e}")
    
    def get_current_metrics(self) -> Optional[ResourceMetrics]:
        """Get current resource metrics"""
        with self.lock:
            return self.current_metrics
    
    def get_metrics_history(self, hours: int = 24) -> List[ResourceMetrics]:
        """Get metrics history for specified hours"""
        cutoff_time = time.time() - (hours * 3600)
        
        with self.lock:
            return [
                metrics for metrics in self.metrics_history
                if metrics.timestamp > cutoff_time
            ]
    
    def get_active_alerts(self) -> List[PerformanceAlert]:
        """Get currently active alerts"""
        return [alert for alert in self.alerts if not alert.resolved]
    
    def get_performance_summary(self) -> Dict:
        """Get comprehensive performance summary"""
        current = self.get_current_metrics()
        if not current:
            return {'status': 'no_data'}
        
        # Calculate averages from recent history
        recent_metrics = self.get_metrics_history(hours=1)
        
        if recent_metrics:
            avg_cpu = sum(m.cpu_percent for m in recent_metrics) / len(recent_metrics)
            avg_memory = sum(m.memory_percent for m in recent_metrics) / len(recent_metrics)
            avg_response_time = sum(m.response_time_avg for m in recent_metrics) / len(recent_metrics)
        else:
            avg_cpu = current.cpu_percent
            avg_memory = current.memory_percent
            avg_response_time = current.response_time_avg
        
        # Determine overall health
        health_score = 100
        if current.cpu_percent > 80: health_score -= 20
        if current.memory_percent > 85: health_score -= 25
        if current.disk_usage_percent > 90: health_score -= 20
        if current.error_rate > 0.1: health_score -= 15
        if current.response_time_avg > 5.0: health_score -= 10
        
        health_status = 'excellent' if health_score > 90 else \
                       'good' if health_score > 75 else \
                       'fair' if health_score > 60 else \
                       'poor' if health_score > 40 else 'critical'
        
        return {
            'health_status': health_status,
            'health_score': max(0, health_score),
            'current_metrics': asdict(current),
            'averages': {
                'cpu_percent': round(avg_cpu, 2),
                'memory_percent': round(avg_memory, 2),
                'response_time_avg': round(avg_response_time, 3)
            },
            'active_alerts': len(self.get_active_alerts()),
            'monitoring_active': self.monitoring_active,
            'optimization_enabled': self.optimization_enabled,
            'timestamp': current.timestamp
        }
    
    def export_metrics(self, filename: str, hours: int = 24):
        """Export metrics to JSON file"""
        try:
            metrics_data = []
            for metrics in self.get_metrics_history(hours):
                metrics_data.append(asdict(metrics))
            
            export_data = {
                'export_timestamp': time.time(),
                'export_period_hours': hours,
                'metrics_count': len(metrics_data),
                'metrics': metrics_data,
                'alerts': [asdict(alert) for alert in self.alerts],
                'thresholds': self.alert_thresholds
            }
            
            with open(filename, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            logger.info(f"📊 Exported {len(metrics_data)} metrics to {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to export metrics: {e}")
            return False

# === GLOBAL RESOURCE MONITOR ===

_resource_monitor = None

def get_resource_monitor() -> ResourceMonitor:
    """Get or create global resource monitor instance"""
    global _resource_monitor
    
    if _resource_monitor is None:
        _resource_monitor = ResourceMonitor()
        _resource_monitor.start_monitoring()
        logger.info("✅ Global resource monitor initialized and started")
    
    return _resource_monitor

def shutdown_resource_monitor():
    """Shutdown global resource monitor"""
    global _resource_monitor
    if _resource_monitor:
        _resource_monitor.stop_monitoring()
        _resource_monitor = None
        logger.info("✅ Global resource monitor shutdown")

# === INTEGRATION HELPERS ===

def get_system_health() -> Dict:
    """Quick system health check"""
    monitor = get_resource_monitor()
    return monitor.get_performance_summary()

def trigger_manual_optimization():
    """Manually trigger performance optimization"""
    try:
        monitor = get_resource_monitor()
        current_metrics = monitor.get_current_metrics()
        if current_metrics:
            monitor._auto_optimize(current_metrics)
            return {'status': 'success', 'message': 'Manual optimization triggered'}
        else:
            return {'status': 'error', 'message': 'No current metrics available'}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}

def set_alert_threshold(metric_name: str, threshold: float) -> bool:
    """Set custom alert threshold"""
    try:
        monitor = get_resource_monitor()
        if metric_name in monitor.alert_thresholds:
            monitor.alert_thresholds[metric_name] = threshold
            logger.info(f"📊 Updated {metric_name} threshold to {threshold}")
            return True
        return False
    except Exception as e:
        logger.error(f"Failed to set threshold: {e}")
        return False

if __name__ == "__main__":
    # Test the resource monitor
    monitor = ResourceMonitor(monitoring_interval=5)
    monitor.start_monitoring()
    
    # Run for 30 seconds
    time.sleep(30)
    
    # Get summary
    summary = monitor.get_performance_summary()
    print(f"Performance summary: {summary}")
    
    # Export metrics
    monitor.export_metrics("test_metrics.json", hours=1)
    
    # Stop monitoring
    monitor.stop_monitoring()
    print("Resource monitor test completed")
