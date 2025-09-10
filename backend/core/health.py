#!/usr/bin/env python3
"""
Production Health Monitoring System
Real-time health checks and service monitoring for CAT CHAT
"""

import time
import logging
import threading
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from enum import Enum

logger = logging.getLogger(__name__)

class ServiceStatus(Enum):
    """Service status enumeration"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"  # Working but with issues
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"

@dataclass
class HealthMetric:
    """Individual health metric data structure"""
    name: str
    status: ServiceStatus
    value: Any
    message: str
    timestamp: datetime
    response_time_ms: Optional[float] = None

@dataclass
class ServiceHealth:
    """Overall service health information"""
    service_name: str
    status: ServiceStatus
    metrics: List[HealthMetric]
    last_check: datetime
    uptime_seconds: float
    error_count: int = 0
    total_requests: int = 0

class HealthMonitor:
    """Production-ready health monitoring system"""
    
    def __init__(self):
        self.services = {}  # Service health data
        self.start_time = datetime.now()
        self.monitoring_enabled = True
        self.check_interval = 30  # seconds between health checks
        self.history_retention = timedelta(hours=24)  # Keep 24 hours of history
        self.health_history = []  # Historical health data
        
        # Circuit breaker states
        self.circuit_breakers = {}
        
        # Start background monitoring
        self.monitor_thread = None
        self._start_monitoring()
        
        logger.info("✅ Health monitoring system initialized")
    
    def _start_monitoring(self):
        """Start background health monitoring thread"""
        if self.monitor_thread and self.monitor_thread.is_alive():
            return
        
        self.monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitor_thread.start()
        logger.info("🔄 Background health monitoring started")
    
    def _monitoring_loop(self):
        """Background monitoring loop"""
        while self.monitoring_enabled:
            try:
                self._perform_health_checks()
                self._cleanup_old_history()
                time.sleep(self.check_interval)
            except Exception as e:
                logger.error(f"❌ Health monitoring error: {e}")
                time.sleep(self.check_interval)
    
    def register_service(self, service_name: str, check_function=None):
        """Register a service for health monitoring"""
        self.services[service_name] = {
            'check_function': check_function,
            'health': ServiceHealth(
                service_name=service_name,
                status=ServiceStatus.UNKNOWN,
                metrics=[],
                last_check=datetime.now(),
                uptime_seconds=0,
                error_count=0,
                total_requests=0
            ),
            'start_time': datetime.now()
        }
        
        # Initialize circuit breaker
        self.circuit_breakers[service_name] = {
            'state': 'CLOSED',  # CLOSED, OPEN, HALF_OPEN
            'failure_count': 0,
            'last_failure_time': None,
            'failure_threshold': 5,
            'recovery_timeout': 60  # seconds
        }
        
        logger.info(f"📊 Registered service for monitoring: {service_name}")
    
    def check_service_health(self, service_name: str) -> ServiceHealth:
        """Check health of a specific service"""
        if service_name not in self.services:
            logger.warning(f"⚠️  Unknown service: {service_name}")
            return ServiceHealth(
                service_name=service_name,
                status=ServiceStatus.UNKNOWN,
                metrics=[],
                last_check=datetime.now(),
                uptime_seconds=0
            )
        
        service_data = self.services[service_name]
        start_time = time.time()
        
        try:
            # Check circuit breaker state
            if self._is_circuit_breaker_open(service_name):
                return self._create_circuit_breaker_health(service_name)
            
            # Perform health check
            metrics = []
            status = ServiceStatus.HEALTHY
            
            # Run custom check function if provided
            if service_data['check_function']:
                try:
                    custom_metrics = service_data['check_function']()
                    if isinstance(custom_metrics, list):
                        metrics.extend(custom_metrics)
                    elif isinstance(custom_metrics, HealthMetric):
                        metrics.append(custom_metrics)
                except Exception as e:
                    logger.error(f"❌ Custom health check failed for {service_name}: {e}")
                    metrics.append(HealthMetric(
                        name="custom_check",
                        status=ServiceStatus.UNHEALTHY,
                        value=False,
                        message=f"Custom check failed: {str(e)}",
                        timestamp=datetime.now(),
                        response_time_ms=(time.time() - start_time) * 1000
                    ))
                    status = ServiceStatus.UNHEALTHY
            
            # Basic connectivity/responsiveness check
            response_time_ms = (time.time() - start_time) * 1000
            
            metrics.append(HealthMetric(
                name="response_time",
                status=ServiceStatus.HEALTHY if response_time_ms < 1000 else ServiceStatus.DEGRADED,
                value=response_time_ms,
                message=f"Response time: {response_time_ms:.2f}ms",
                timestamp=datetime.now(),
                response_time_ms=response_time_ms
            ))
            
            # Calculate uptime
            uptime_seconds = (datetime.now() - service_data['start_time']).total_seconds()
            
            # Update service health
            service_health = ServiceHealth(
                service_name=service_name,
                status=status,
                metrics=metrics,
                last_check=datetime.now(),
                uptime_seconds=uptime_seconds,
                error_count=service_data['health'].error_count,
                total_requests=service_data['health'].total_requests + 1
            )
            
            service_data['health'] = service_health
            
            # Reset circuit breaker on success
            self._reset_circuit_breaker(service_name)
            
            return service_health
            
        except Exception as e:
            logger.error(f"❌ Health check failed for {service_name}: {e}")
            
            # Record failure in circuit breaker
            self._record_failure(service_name)
            
            error_health = ServiceHealth(
                service_name=service_name,
                status=ServiceStatus.UNHEALTHY,
                metrics=[HealthMetric(
                    name="error",
                    status=ServiceStatus.UNHEALTHY,
                    value=False,
                    message=f"Health check error: {str(e)}",
                    timestamp=datetime.now(),
                    response_time_ms=(time.time() - start_time) * 1000
                )],
                last_check=datetime.now(),
                uptime_seconds=(datetime.now() - service_data['start_time']).total_seconds(),
                error_count=service_data['health'].error_count + 1,
                total_requests=service_data['health'].total_requests + 1
            )
            
            service_data['health'] = error_health
            return error_health
    
    def get_overall_health(self) -> Dict[str, Any]:
        """Get overall system health status"""
        if not self.services:
            return {
                'status': ServiceStatus.UNKNOWN.value,
                'message': 'No services registered',
                'timestamp': datetime.now().isoformat(),
                'uptime_seconds': (datetime.now() - self.start_time).total_seconds()
            }
        
        # Check all services
        service_statuses = []
        unhealthy_services = []
        degraded_services = []
        
        for service_name in self.services:
            health = self.check_service_health(service_name)
            service_statuses.append(health.status)
            
            if health.status == ServiceStatus.UNHEALTHY:
                unhealthy_services.append(service_name)
            elif health.status == ServiceStatus.DEGRADED:
                degraded_services.append(service_name)
        
        # Determine overall status
        if unhealthy_services:
            overall_status = ServiceStatus.UNHEALTHY
            message = f"Unhealthy services: {', '.join(unhealthy_services)}"
        elif degraded_services:
            overall_status = ServiceStatus.DEGRADED
            message = f"Degraded services: {', '.join(degraded_services)}"
        else:
            overall_status = ServiceStatus.HEALTHY
            message = "All services healthy"
        
        return {
            'status': overall_status.value,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'uptime_seconds': (datetime.now() - self.start_time).total_seconds(),
            'services': {
                name: asdict(data['health']) 
                for name, data in self.services.items()
            },
            'circuit_breakers': self.circuit_breakers,
            'summary': {
                'total_services': len(self.services),
                'healthy_services': len([s for s in service_statuses if s == ServiceStatus.HEALTHY]),
                'degraded_services': len(degraded_services),
                'unhealthy_services': len(unhealthy_services)
            }
        }
    
    def _perform_health_checks(self):
        """Perform health checks on all registered services"""
        for service_name in self.services:
            try:
                health = self.check_service_health(service_name)
                
                # Store in history
                self.health_history.append({
                    'timestamp': datetime.now(),
                    'service': service_name,
                    'status': health.status.value,
                    'metrics': [asdict(m) for m in health.metrics]
                })
                
            except Exception as e:
                logger.error(f"❌ Background health check failed for {service_name}: {e}")
    
    def _cleanup_old_history(self):
        """Clean up old health history data"""
        cutoff_time = datetime.now() - self.history_retention
        self.health_history = [
            entry for entry in self.health_history 
            if entry['timestamp'] > cutoff_time
        ]
    
    def _is_circuit_breaker_open(self, service_name: str) -> bool:
        """Check if circuit breaker is open for a service"""
        breaker = self.circuit_breakers.get(service_name, {})
        
        if breaker.get('state') == 'OPEN':
            # Check if recovery timeout has passed
            if breaker.get('last_failure_time'):
                time_since_failure = (datetime.now() - breaker['last_failure_time']).total_seconds()
                if time_since_failure > breaker.get('recovery_timeout', 60):
                    # Move to half-open state
                    breaker['state'] = 'HALF_OPEN'
                    logger.info(f"🔄 Circuit breaker for {service_name} moved to HALF_OPEN")
                    return False
                return True
        
        return False
    
    def _record_failure(self, service_name: str):
        """Record a failure for circuit breaker logic"""
        breaker = self.circuit_breakers.get(service_name, {})
        breaker['failure_count'] = breaker.get('failure_count', 0) + 1
        breaker['last_failure_time'] = datetime.now()
        
        # Open circuit breaker if threshold exceeded
        if breaker['failure_count'] >= breaker.get('failure_threshold', 5):
            breaker['state'] = 'OPEN'
            logger.warning(f"⚠️  Circuit breaker OPENED for {service_name} after {breaker['failure_count']} failures")
    
    def _reset_circuit_breaker(self, service_name: str):
        """Reset circuit breaker on successful operation"""
        breaker = self.circuit_breakers.get(service_name, {})
        if breaker.get('state') in ['HALF_OPEN', 'OPEN']:
            breaker['state'] = 'CLOSED'
            breaker['failure_count'] = 0
            logger.info(f"✅ Circuit breaker CLOSED for {service_name}")
    
    def _create_circuit_breaker_health(self, service_name: str) -> ServiceHealth:
        """Create health status when circuit breaker is open"""
        return ServiceHealth(
            service_name=service_name,
            status=ServiceStatus.UNHEALTHY,
            metrics=[HealthMetric(
                name="circuit_breaker",
                status=ServiceStatus.UNHEALTHY,
                value=False,
                message="Circuit breaker is OPEN - service temporarily disabled",
                timestamp=datetime.now()
            )],
            last_check=datetime.now(),
            uptime_seconds=0,
            error_count=self.services[service_name]['health'].error_count,
            total_requests=self.services[service_name]['health'].total_requests
        )
    
    def get_health_history(self, service_name: str = None, hours: int = 1) -> List[Dict]:
        """Get health history for analysis"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        history = [
            entry for entry in self.health_history
            if entry['timestamp'] > cutoff_time
        ]
        
        if service_name:
            history = [entry for entry in history if entry['service'] == service_name]
        
        return history
    
    def stop_monitoring(self):
        """Stop the health monitoring system"""
        self.monitoring_enabled = False
        if self.monitor_thread and self.monitor_thread.is_alive():
            self.monitor_thread.join(timeout=5)
        logger.info("🛑 Health monitoring stopped")

# Global health monitor instance
health_monitor = HealthMonitor()

def get_health_monitor() -> HealthMonitor:
    """Get the global health monitor instance"""
    return health_monitor
