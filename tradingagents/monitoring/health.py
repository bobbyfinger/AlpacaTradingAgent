"""
Health checking for LLM provider system.
"""

import asyncio
import time
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import json


class HealthStatus(Enum):
    """Health status enumeration."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


@dataclass
class ProviderHealth:
    """Health status for a specific provider."""
    provider_name: str
    status: HealthStatus = HealthStatus.UNKNOWN
    last_check: Optional[datetime] = None
    response_time: Optional[float] = None
    error_message: Optional[str] = None
    consecutive_failures: int = 0
    last_success: Optional[datetime] = None
    uptime_percentage: float = 100.0
    total_checks: int = 0
    successful_checks: int = 0
    
    @property
    def is_healthy(self) -> bool:
        """Check if provider is considered healthy."""
        return self.status == HealthStatus.HEALTHY
    
    @property
    def is_available(self) -> bool:
        """Check if provider is available (not unhealthy)."""
        return self.status != HealthStatus.UNHEALTHY


@dataclass
class SystemHealth:
    """Overall system health status."""
    status: HealthStatus = HealthStatus.UNKNOWN
    timestamp: datetime = field(default_factory=datetime.now)
    provider_health: Dict[str, ProviderHealth] = field(default_factory=dict)
    system_metrics: Dict[str, Any] = field(default_factory=dict)
    active_alerts: List[str] = field(default_factory=list)
    overall_uptime: float = 100.0
    
    @property
    def healthy_providers(self) -> List[str]:
        """Get list of healthy providers."""
        return [
            name for name, health in self.provider_health.items()
            if health.is_healthy
        ]
    
    @property
    def available_providers(self) -> List[str]:
        """Get list of available providers."""
        return [
            name for name, health in self.provider_health.items()
            if health.is_available
        ]
    
    @property
    def unhealthy_providers(self) -> List[str]:
        """Get list of unhealthy providers."""
        return [
            name for name, health in self.provider_health.items()
            if not health.is_available
        ]


class HealthChecker:
    """Health checking system for LLM providers."""
    
    def __init__(self, check_interval: int = 60):
        self.check_interval = check_interval
        self.provider_health: Dict[str, ProviderHealth] = {}
        self.health_checks: Dict[str, Callable] = {}
        self.system_health = SystemHealth()
        self._running = False
        self._check_task: Optional[asyncio.Task] = None
        
    def register_provider(self, provider_name: str, health_check: Callable):
        """Register a provider with its health check function."""
        self.provider_health[provider_name] = ProviderHealth(
            provider_name=provider_name
        )
        self.health_checks[provider_name] = health_check
    
    def unregister_provider(self, provider_name: str):
        """Unregister a provider."""
        self.provider_health.pop(provider_name, None)
        self.health_checks.pop(provider_name, None)
    
    async def start_monitoring(self):
        """Start continuous health monitoring."""
        if self._running:
            return
            
        self._running = True
        self._check_task = asyncio.create_task(self._monitor_loop())
    
    async def stop_monitoring(self):
        """Stop health monitoring."""
        self._running = False
        if self._check_task:
            self._check_task.cancel()
            try:
                await self._check_task
            except asyncio.CancelledError:
                pass
    
    async def check_provider_health(self, provider_name: str) -> ProviderHealth:
        """Check health of a specific provider."""
        if provider_name not in self.health_checks:
            return self.provider_health.get(provider_name, ProviderHealth(
                provider_name=provider_name,
                status=HealthStatus.UNKNOWN,
                error_message="No health check registered"
            ))
        
        health = self.provider_health[provider_name]
        health.last_check = datetime.now()
        health.total_checks += 1
        
        try:
            start_time = time.time()
            result = await self.health_checks[provider_name]()
            response_time = time.time() - start_time
            
            if isinstance(result, bool):
                is_healthy = result
                error_message = None
            elif isinstance(result, dict):
                is_healthy = result.get('healthy', False)
                error_message = result.get('error')
                response_time = result.get('response_time', response_time)
            else:
                is_healthy = bool(result)
                error_message = None
            
            if is_healthy:
                health.status = HealthStatus.HEALTHY
                health.response_time = response_time
                health.error_message = None
                health.consecutive_failures = 0
                health.last_success = datetime.now()
                health.successful_checks += 1
            else:
                health.status = HealthStatus.UNHEALTHY
                health.error_message = error_message or "Health check failed"
                health.consecutive_failures += 1
                
        except Exception as e:
            health.status = HealthStatus.UNHEALTHY
            health.error_message = str(e)
            health.consecutive_failures += 1
        
        # Calculate uptime percentage
        if health.total_checks > 0:
            health.uptime_percentage = (health.successful_checks / health.total_checks) * 100
        
        return health
    
    async def check_all_providers(self) -> Dict[str, ProviderHealth]:
        """Check health of all registered providers."""
        tasks = []
        for provider_name in self.health_checks.keys():
            task = asyncio.create_task(self.check_provider_health(provider_name))
            tasks.append((provider_name, task))
        
        results = {}
        for provider_name, task in tasks:
            try:
                results[provider_name] = await task
            except Exception as e:
                health = self.provider_health.get(provider_name, ProviderHealth(
                    provider_name=provider_name
                ))
                health.status = HealthStatus.UNHEALTHY
                health.error_message = f"Health check error: {str(e)}"
                health.consecutive_failures += 1
                results[provider_name] = health
        
        self.provider_health.update(results)
        return results
    
    def get_system_health(self) -> SystemHealth:
        """Get overall system health."""
        # Update provider health in system health
        self.system_health.provider_health = dict(self.provider_health)
        
        # Determine overall system status
        if not self.provider_health:
            self.system_health.status = HealthStatus.UNKNOWN
        elif all(health.is_healthy for health in self.provider_health.values()):
            self.system_health.status = HealthStatus.HEALTHY
        elif any(health.is_healthy for health in self.provider_health.values()):
            self.system_health.status = HealthStatus.DEGRADED
        else:
            self.system_health.status = HealthStatus.UNHEALTHY
        
        # Calculate overall uptime
        if self.provider_health:
            total_uptime = sum(
                health.uptime_percentage for health in self.provider_health.values()
            )
            self.system_health.overall_uptime = total_uptime / len(self.provider_health)
        
        self.system_health.timestamp = datetime.now()
        return self.system_health
    
    def get_provider_health(self, provider_name: str) -> Optional[ProviderHealth]:
        """Get health status for a specific provider."""
        return self.provider_health.get(provider_name)
    
    def is_provider_healthy(self, provider_name: str) -> bool:
        """Check if a provider is healthy."""
        health = self.get_provider_health(provider_name)
        return health.is_healthy if health else False
    
    def is_provider_available(self, provider_name: str) -> bool:
        """Check if a provider is available."""
        health = self.get_provider_health(provider_name)
        return health.is_available if health else False
    
    def get_healthy_providers(self) -> List[str]:
        """Get list of healthy providers."""
        return [
            name for name, health in self.provider_health.items()
            if health.is_healthy
        ]
    
    def get_available_providers(self) -> List[str]:
        """Get list of available providers."""
        return [
            name for name, health in self.provider_health.items()
            if health.is_available
        ]
    
    def export_health_status(self, filepath: str):
        """Export health status to JSON file."""
        system_health = self.get_system_health()
        
        # Convert to serializable format
        export_data = {
            'status': system_health.status.value,
            'timestamp': system_health.timestamp.isoformat(),
            'overall_uptime': system_health.overall_uptime,
            'providers': {}
        }
        
        for name, health in system_health.provider_health.items():
            export_data['providers'][name] = {
                'status': health.status.value,
                'last_check': health.last_check.isoformat() if health.last_check else None,
                'response_time': health.response_time,
                'error_message': health.error_message,
                'consecutive_failures': health.consecutive_failures,
                'last_success': health.last_success.isoformat() if health.last_success else None,
                'uptime_percentage': health.uptime_percentage,
                'total_checks': health.total_checks,
                'successful_checks': health.successful_checks
            }
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2)
    
    async def _monitor_loop(self):
        """Main monitoring loop."""
        while self._running:
            try:
                await self.check_all_providers()
                await asyncio.sleep(self.check_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Health monitoring error: {e}")
                await asyncio.sleep(self.check_interval)


# Default health check functions
async def default_provider_health_check(provider) -> Dict[str, Any]:
    """Default health check for providers."""
    try:
        start_time = time.time()
        
        # Try to get models (basic connectivity test)
        models = await provider.get_models()
        response_time = time.time() - start_time
        
        return {
            'healthy': True,
            'response_time': response_time,
            'models_count': len(models) if models else 0
        }
    except Exception as e:
        return {
            'healthy': False,
            'error': str(e)
        }