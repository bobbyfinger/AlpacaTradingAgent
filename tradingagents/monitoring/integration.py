"""
Integration between monitoring system and LLM providers.
"""

import asyncio
import time
from typing import Dict, Any, Optional
import logging

from .metrics import MetricsCollector
from .health import HealthChecker, default_provider_health_check
from .alerts import AlertManager, NotificationHandlers
from .dashboard import MonitoringDashboard
from ..providers.registry import ProviderRegistry

logger = logging.getLogger(__name__)


class MonitoringIntegration:
    """
    Integrates monitoring capabilities with the LLM provider system.
    
    This class provides a unified interface for monitoring all LLM providers,
    including metrics collection, health checking, alerting, and dashboard creation.
    """
    
    def __init__(self):
        self.metrics_collector = MetricsCollector()
        self.health_checker = HealthChecker()
        self.alert_manager = AlertManager()
        self.dashboard = MonitoringDashboard(
            self.metrics_collector,
            self.health_checker,
            self.alert_manager
        )
        
        # Setup default notification handlers
        self.alert_manager.add_notification_handler(
            NotificationHandlers.console_logger
        )
        
        self._monitoring_active = False
        self._health_check_task = None
        
    async def start_monitoring(self, metrics_interval: int = 30, health_interval: int = 60):
        """
        Start monitoring for all registered providers.
        
        Args:
            metrics_interval: Interval for system metrics collection (seconds)
            health_interval: Interval for health checks (seconds)
        """
        if self._monitoring_active:
            logger.warning("Monitoring is already active")
            return
        
        # Register all existing providers for health checking
        await self._register_providers_for_health_check()
        
        # Start metrics collection
        self.metrics_collector.start_monitoring(metrics_interval)
        
        # Start health checking
        await self.health_checker.start_monitoring()
        
        self._monitoring_active = True
        logger.info("Monitoring started successfully")
    
    async def stop_monitoring(self):
        """Stop all monitoring activities."""
        if not self._monitoring_active:
            return
        
        # Stop metrics collection
        self.metrics_collector.stop_monitoring()
        
        # Stop health checking
        await self.health_checker.stop_monitoring()
        
        self._monitoring_active = False
        logger.info("Monitoring stopped")
    
    async def _register_providers_for_health_check(self):
        """Register all providers for health checking."""
        provider_names = ProviderRegistry.list_providers()
        
        for provider_name in provider_names:
            try:
                # Get provider instance (if available)
                try:
                    # Try to get an instance with minimal config for health checking
                    provider_class = ProviderRegistry.get_provider_class(provider_name)
                    
                    # Create a health check function for this provider
                    async def health_check_factory(name):
                        async def check():
                            try:
                                # Try to get provider instance from registry cache
                                instances = ProviderRegistry._instances
                                for key, instance in instances.items():
                                    if key.startswith(name):
                                        return await default_provider_health_check(instance)
                                
                                # If no cached instance, try to create a temporary one
                                # This will fail for most providers without proper config
                                return {
                                    'healthy': False,
                                    'error': 'No provider instance available for health check'
                                }
                            except Exception as e:
                                return {
                                    'healthy': False,
                                    'error': f'Health check failed: {str(e)}'
                                }
                        return check
                    
                    self.health_checker.register_provider(
                        provider_name,
                        health_check_factory(provider_name)
                    )
                    
                    logger.info(f"Registered health check for provider: {provider_name}")
                    
                except Exception as e:
                    logger.warning(f"Failed to register health check for {provider_name}: {e}")
                    
            except Exception as e:
                logger.error(f"Error setting up health check for {provider_name}: {e}")
    
    def record_provider_request(self, provider_name: str, model: str, 
                              success: bool, response_time: Optional[float] = None,
                              error_type: Optional[str] = None, 
                              error_message: Optional[str] = None):
        """
        Record a provider request for metrics collection.
        
        Args:
            provider_name: Name of the provider
            model: Model name used
            success: Whether the request was successful
            response_time: Response time in seconds (for successful requests)
            error_type: Type of error (for failed requests)
            error_message: Error message (for failed requests)
        """
        request_id = self.metrics_collector.record_request_start(provider_name, model)
        
        if success and response_time is not None:
            self.metrics_collector.record_request_success(request_id, response_time)
        elif not success:
            self.metrics_collector.record_request_error(
                request_id, 
                error_type or "Unknown", 
                error_message or "Request failed"
            )
    
    def evaluate_alerts(self):
        """Evaluate all alert rules against current metrics and health data."""
        metrics = self.metrics_collector.get_performance_summary()
        system_health = self.health_checker.get_system_health()
        
        # Convert system health to dict for evaluation
        health_data = {
            'provider_health': {
                name: {
                    'status': health.status.value,
                    'last_check': health.last_check,
                    'response_time': health.response_time,
                    'consecutive_failures': health.consecutive_failures,
                    'uptime_percentage': health.uptime_percentage
                }
                for name, health in system_health.provider_health.items()
            },
            'overall_status': system_health.status.value,
            'overall_uptime': system_health.overall_uptime
        }
        
        self.alert_manager.evaluate_rules(metrics, health_data)
    
    def get_monitoring_summary(self) -> Dict[str, Any]:
        """Get a comprehensive monitoring summary."""
        return {
            'monitoring_active': self._monitoring_active,
            'system_health': self.health_checker.get_system_health().__dict__,
            'performance_metrics': self.metrics_collector.get_performance_summary(),
            'alert_statistics': self.alert_manager.get_alert_statistics(),
            'active_alerts': [
                alert.to_dict() for alert in self.alert_manager.get_active_alerts()
            ],
            'registered_providers': ProviderRegistry.list_providers()
        }
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Get complete dashboard data."""
        return self.dashboard.get_dashboard_data()
    
    def export_monitoring_data(self, base_filepath: str):
        """
        Export all monitoring data to files.
        
        Args:
            base_filepath: Base filepath (without extension)
        """
        try:
            # Export metrics
            self.metrics_collector.export_metrics(f"{base_filepath}_metrics.json")
            
            # Export health status
            self.health_checker.export_health_status(f"{base_filepath}_health.json")
            
            # Export alerts
            self.alert_manager.export_alerts(f"{base_filepath}_alerts.json")
            
            # Export dashboard data
            self.dashboard.export_dashboard_data(f"{base_filepath}_dashboard.json")
            
            logger.info(f"Monitoring data exported to {base_filepath}_*.json")
            
        except Exception as e:
            logger.error(f"Failed to export monitoring data: {e}")
    
    def add_file_logger(self, filepath: str):
        """Add file logging for alerts."""
        self.alert_manager.add_notification_handler(
            NotificationHandlers.file_logger(filepath)
        )
    
    def add_email_alerts(self, smtp_config: Dict[str, Any]):
        """Add email notifications for alerts."""
        self.alert_manager.add_notification_handler(
            NotificationHandlers.email_notifier(smtp_config)
        )
    
    def add_webhook_alerts(self, webhook_url: str):
        """Add webhook notifications for alerts."""
        self.alert_manager.add_notification_handler(
            NotificationHandlers.webhook_notifier(webhook_url)
        )


# Global monitoring integration instance
_monitoring_integration: Optional[MonitoringIntegration] = None


def get_monitoring_integration() -> MonitoringIntegration:
    """Get the global monitoring integration instance."""
    global _monitoring_integration
    if _monitoring_integration is None:
        _monitoring_integration = MonitoringIntegration()
    return _monitoring_integration


async def start_monitoring(metrics_interval: int = 30, health_interval: int = 60):
    """Start monitoring for all providers."""
    integration = get_monitoring_integration()
    await integration.start_monitoring(metrics_interval, health_interval)


async def stop_monitoring():
    """Stop monitoring."""
    integration = get_monitoring_integration()
    await integration.stop_monitoring()


def record_provider_request(provider_name: str, model: str, 
                          success: bool, response_time: Optional[float] = None,
                          error_type: Optional[str] = None, 
                          error_message: Optional[str] = None):
    """Record a provider request."""
    integration = get_monitoring_integration()
    integration.record_provider_request(
        provider_name, model, success, response_time, error_type, error_message
    )


def get_monitoring_summary() -> Dict[str, Any]:
    """Get monitoring summary."""
    integration = get_monitoring_integration()
    return integration.get_monitoring_summary()


def get_dashboard_data() -> Dict[str, Any]:
    """Get dashboard data."""
    integration = get_monitoring_integration()
    return integration.get_dashboard_data()