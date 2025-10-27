"""
Metrics collection for LLM provider performance monitoring.
"""

import time
import threading
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from collections import defaultdict, deque
import psutil
import json


@dataclass
class ProviderMetrics:
    """Metrics for a specific provider."""
    provider_name: str
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    total_response_time: float = 0.0
    min_response_time: float = float('inf')
    max_response_time: float = 0.0
    error_types: Dict[str, int] = field(default_factory=dict)
    last_request_time: Optional[datetime] = None
    last_success_time: Optional[datetime] = None
    last_error_time: Optional[datetime] = None
    model_usage: Dict[str, int] = field(default_factory=dict)
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate as percentage."""
        if self.total_requests == 0:
            return 0.0
        return (self.successful_requests / self.total_requests) * 100
    
    @property
    def average_response_time(self) -> float:
        """Calculate average response time."""
        if self.successful_requests == 0:
            return 0.0
        return self.total_response_time / self.successful_requests
    
    @property
    def error_rate(self) -> float:
        """Calculate error rate as percentage."""
        if self.total_requests == 0:
            return 0.0
        return (self.failed_requests / self.total_requests) * 100


@dataclass
class SystemMetrics:
    """System-wide metrics."""
    cpu_usage: float = 0.0
    memory_usage: float = 0.0
    memory_available: float = 0.0
    disk_usage: float = 0.0
    active_threads: int = 0
    timestamp: datetime = field(default_factory=datetime.now)


class MetricsCollector:
    """Collects and manages metrics for LLM providers."""
    
    def __init__(self, max_history_size: int = 1000):
        self.max_history_size = max_history_size
        self.provider_metrics: Dict[str, ProviderMetrics] = {}
        self.system_metrics_history: deque = deque(maxlen=max_history_size)
        self.request_history: deque = deque(maxlen=max_history_size)
        self._lock = threading.Lock()
        self._running = False
        self._system_monitor_thread: Optional[threading.Thread] = None
        
    def start_monitoring(self, interval: int = 30):
        """Start system monitoring in background thread."""
        if self._running:
            return
            
        self._running = True
        self._system_monitor_thread = threading.Thread(
            target=self._monitor_system,
            args=(interval,),
            daemon=True
        )
        self._system_monitor_thread.start()
    
    def stop_monitoring(self):
        """Stop system monitoring."""
        self._running = False
        if self._system_monitor_thread:
            self._system_monitor_thread.join(timeout=5)
    
    def record_request_start(self, provider_name: str, model: str) -> str:
        """Record the start of a provider request."""
        request_id = f"{provider_name}_{model}_{int(time.time() * 1000000)}"
        
        with self._lock:
            if provider_name not in self.provider_metrics:
                self.provider_metrics[provider_name] = ProviderMetrics(
                    provider_name=provider_name
                )
            
            self.request_history.append({
                'request_id': request_id,
                'provider': provider_name,
                'model': model,
                'start_time': time.time(),
                'status': 'started'
            })
        
        return request_id
    
    def record_request_success(self, request_id: str, response_time: float):
        """Record a successful provider request."""
        with self._lock:
            for i, req in enumerate(reversed(self.request_history)):
                if req['request_id'] == request_id:
                    req_idx = len(self.request_history) - 1 - i
                    self.request_history[req_idx].update({
                        'status': 'success',
                        'response_time': response_time,
                        'end_time': time.time()
                    })
                    
                    provider_name = req['provider']
                    model = req['model']
                    metrics = self.provider_metrics[provider_name]
                    
                    metrics.total_requests += 1
                    metrics.successful_requests += 1
                    metrics.total_response_time += response_time
                    metrics.min_response_time = min(metrics.min_response_time, response_time)
                    metrics.max_response_time = max(metrics.max_response_time, response_time)
                    metrics.last_request_time = datetime.now()
                    metrics.last_success_time = datetime.now()
                    metrics.model_usage[model] = metrics.model_usage.get(model, 0) + 1
                    break
    
    def record_request_error(self, request_id: str, error_type: str, error_message: str):
        """Record a failed provider request."""
        with self._lock:
            for i, req in enumerate(reversed(self.request_history)):
                if req['request_id'] == request_id:
                    req_idx = len(self.request_history) - 1 - i
                    response_time = time.time() - req['start_time']
                    self.request_history[req_idx].update({
                        'status': 'error',
                        'error_type': error_type,
                        'error_message': error_message,
                        'response_time': response_time,
                        'end_time': time.time()
                    })
                    
                    provider_name = req['provider']
                    metrics = self.provider_metrics[provider_name]
                    
                    metrics.total_requests += 1
                    metrics.failed_requests += 1
                    metrics.last_request_time = datetime.now()
                    metrics.last_error_time = datetime.now()
                    metrics.error_types[error_type] = metrics.error_types.get(error_type, 0) + 1
                    break
    
    def get_provider_metrics(self, provider_name: str) -> Optional[ProviderMetrics]:
        """Get metrics for a specific provider."""
        with self._lock:
            return self.provider_metrics.get(provider_name)
    
    def get_all_provider_metrics(self) -> Dict[str, ProviderMetrics]:
        """Get metrics for all providers."""
        with self._lock:
            return dict(self.provider_metrics)
    
    def get_system_metrics(self) -> SystemMetrics:
        """Get current system metrics."""
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        return SystemMetrics(
            cpu_usage=cpu_percent,
            memory_usage=memory.percent,
            memory_available=memory.available / (1024**3),  # GB
            disk_usage=disk.percent,
            active_threads=threading.active_count(),
            timestamp=datetime.now()
        )
    
    def get_system_metrics_history(self, hours: int = 24) -> List[SystemMetrics]:
        """Get system metrics history for the specified hours."""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        with self._lock:
            return [
                metrics for metrics in self.system_metrics_history
                if metrics.timestamp >= cutoff_time
            ]
    
    def get_recent_requests(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent request history."""
        with self._lock:
            return list(self.request_history)[-limit:]
    
    def get_error_summary(self, hours: int = 24) -> Dict[str, Dict[str, int]]:
        """Get error summary by provider for the specified hours."""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        error_summary = defaultdict(lambda: defaultdict(int))
        
        with self._lock:
            for req in self.request_history:
                if req.get('status') == 'error' and req.get('end_time'):
                    req_time = datetime.fromtimestamp(req['end_time'])
                    if req_time >= cutoff_time:
                        provider = req['provider']
                        error_type = req.get('error_type', 'Unknown')
                        error_summary[provider][error_type] += 1
        
        return dict(error_summary)
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary."""
        with self._lock:
            summary = {
                'providers': {},
                'system': self.get_system_metrics().__dict__,
                'total_requests': sum(m.total_requests for m in self.provider_metrics.values()),
                'total_successful': sum(m.successful_requests for m in self.provider_metrics.values()),
                'total_failed': sum(m.failed_requests for m in self.provider_metrics.values()),
                'timestamp': datetime.now().isoformat()
            }
            
            for provider_name, metrics in self.provider_metrics.items():
                summary['providers'][provider_name] = {
                    'total_requests': metrics.total_requests,
                    'success_rate': metrics.success_rate,
                    'error_rate': metrics.error_rate,
                    'average_response_time': metrics.average_response_time,
                    'min_response_time': metrics.min_response_time if metrics.min_response_time != float('inf') else 0,
                    'max_response_time': metrics.max_response_time,
                    'model_usage': dict(metrics.model_usage),
                    'error_types': dict(metrics.error_types),
                    'last_success_time': metrics.last_success_time.isoformat() if metrics.last_success_time else None,
                    'last_error_time': metrics.last_error_time.isoformat() if metrics.last_error_time else None
                }
            
            return summary
    
    def export_metrics(self, filepath: str):
        """Export metrics to JSON file."""
        summary = self.get_performance_summary()
        
        with open(filepath, 'w') as f:
            json.dump(summary, f, indent=2, default=str)
    
    def reset_metrics(self):
        """Reset all metrics."""
        with self._lock:
            self.provider_metrics.clear()
            self.request_history.clear()
            self.system_metrics_history.clear()
    
    def _monitor_system(self, interval: int):
        """Background thread to monitor system metrics."""
        while self._running:
            try:
                metrics = self.get_system_metrics()
                with self._lock:
                    self.system_metrics_history.append(metrics)
                time.sleep(interval)
            except Exception as e:
                # Log error but continue monitoring
                print(f"System monitoring error: {e}")
                time.sleep(interval)