"""
Alert management for LLM provider monitoring system.
"""

import asyncio
import smtplib
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import json
import logging

# Handle email imports for Python 3.13+ compatibility
try:
    from email.mime.text import MimeText
    from email.mime.multipart import MimeMultipart
except ImportError:
    MimeText = None
    MimeMultipart = None


class AlertSeverity(Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class Alert:
    """Alert data structure."""
    id: str
    severity: AlertSeverity
    title: str
    message: str
    provider: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)
    resolved: bool = False
    resolved_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def resolve(self):
        """Mark alert as resolved."""
        self.resolved = True
        self.resolved_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert alert to dictionary."""
        return {
            'id': self.id,
            'severity': self.severity.value,
            'title': self.title,
            'message': self.message,
            'provider': self.provider,
            'timestamp': self.timestamp.isoformat(),
            'resolved': self.resolved,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'metadata': self.metadata
        }


@dataclass
class AlertRule:
    """Alert rule configuration."""
    id: str
    name: str
    severity: AlertSeverity
    condition: str  # Python expression that evaluates to boolean
    message_template: str
    enabled: bool = True
    cooldown_minutes: int = 5
    last_triggered: Optional[datetime] = None
    trigger_count: int = 0


class AlertManager:
    """Manages alerts and notifications for the monitoring system."""
    
    def __init__(self):
        self.alerts: List[Alert] = []
        self.alert_rules: Dict[str, AlertRule] = {}
        self.notification_handlers: List[Callable] = []
        self.logger = logging.getLogger(__name__)
        
        # Default alert rules
        self._setup_default_rules()
    
    def add_alert(self, severity: AlertSeverity, title: str, message: str, 
                  provider: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None) -> Alert:
        """Add a new alert."""
        alert_id = f"{severity.value}_{int(datetime.now().timestamp())}"
        alert = Alert(
            id=alert_id,
            severity=severity,
            title=title,
            message=message,
            provider=provider,
            metadata=metadata or {}
        )
        
        self.alerts.append(alert)
        self.logger.warning(f"Alert created: {severity.value.upper()} - {title}")
        
        # Trigger notifications
        self._trigger_notifications(alert)
        
        return alert
    
    def resolve_alert(self, alert_id: str) -> bool:
        """Resolve an alert by ID."""
        for alert in self.alerts:
            if alert.id == alert_id and not alert.resolved:
                alert.resolve()
                self.logger.info(f"Alert resolved: {alert_id}")
                return True
        return False
    
    def get_active_alerts(self, severity: Optional[AlertSeverity] = None,
                         provider: Optional[str] = None) -> List[Alert]:
        """Get active (unresolved) alerts."""
        alerts = [alert for alert in self.alerts if not alert.resolved]
        
        if severity:
            alerts = [alert for alert in alerts if alert.severity == severity]
        
        if provider:
            alerts = [alert for alert in alerts if alert.provider == provider]
        
        return sorted(alerts, key=lambda a: a.timestamp, reverse=True)
    
    def get_alert_history(self, hours: int = 24) -> List[Alert]:
        """Get alert history for the specified hours."""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        return [
            alert for alert in self.alerts
            if alert.timestamp >= cutoff_time
        ]
    
    def add_alert_rule(self, rule: AlertRule):
        """Add an alert rule."""
        self.alert_rules[rule.id] = rule
    
    def remove_alert_rule(self, rule_id: str):
        """Remove an alert rule."""
        self.alert_rules.pop(rule_id, None)
    
    def evaluate_rules(self, metrics: Dict[str, Any], health_data: Dict[str, Any]):
        """Evaluate all alert rules against current data."""
        context = {
            'metrics': metrics,
            'health': health_data,
            'datetime': datetime,
            'timedelta': timedelta
        }
        
        for rule in self.alert_rules.values():
            if not rule.enabled:
                continue
            
            # Check cooldown
            if (rule.last_triggered and 
                datetime.now() - rule.last_triggered < timedelta(minutes=rule.cooldown_minutes)):
                continue
            
            try:
                # Evaluate condition
                if eval(rule.condition, {"__builtins__": {}}, context):
                    self._trigger_rule(rule, context)
            except Exception as e:
                self.logger.error(f"Error evaluating alert rule {rule.id}: {e}")
    
    def add_notification_handler(self, handler: Callable[[Alert], None]):
        """Add a notification handler."""
        self.notification_handlers.append(handler)
    
    def get_alert_statistics(self) -> Dict[str, Any]:
        """Get alert statistics."""
        active_alerts = self.get_active_alerts()
        recent_alerts = self.get_alert_history(24)
        
        severity_counts = {}
        for alert in active_alerts:
            severity_counts[alert.severity.value] = severity_counts.get(alert.severity.value, 0) + 1
        
        return {
            'total_active': len(active_alerts),
            'total_recent_24h': len(recent_alerts),
            'severity_breakdown': severity_counts,
            'most_common_severity': max(severity_counts.items(), key=lambda x: x[1])[0] if severity_counts else None
        }
    
    def export_alerts(self, filepath: str, include_resolved: bool = False):
        """Export alerts to JSON file."""
        alerts_to_export = [
            alert.to_dict() for alert in self.alerts
            if include_resolved or not alert.resolved
        ]
        
        export_data = {
            'alerts': alerts_to_export,
            'rules': {
                rule_id: {
                    'id': rule.id,
                    'name': rule.name,
                    'severity': rule.severity.value,
                    'condition': rule.condition,
                    'message_template': rule.message_template,
                    'enabled': rule.enabled,
                    'cooldown_minutes': rule.cooldown_minutes,
                    'trigger_count': rule.trigger_count
                }
                for rule_id, rule in self.alert_rules.items()
            },
            'statistics': self.get_alert_statistics(),
            'export_timestamp': datetime.now().isoformat()
        }
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2)
    
    def _trigger_rule(self, rule: AlertRule, context: Dict[str, Any]):
        """Trigger an alert rule."""
        rule.last_triggered = datetime.now()
        rule.trigger_count += 1
        
        # Format message
        try:
            message = rule.message_template.format(**context)
        except KeyError:
            message = rule.message_template
        
        # Create alert
        self.add_alert(
            severity=rule.severity,
            title=f"Rule: {rule.name}",
            message=message,
            metadata={'rule_id': rule.id, 'trigger_count': rule.trigger_count}
        )
    
    def _trigger_notifications(self, alert: Alert):
        """Trigger all notification handlers for an alert."""
        for handler in self.notification_handlers:
            try:
                handler(alert)
            except Exception as e:
                self.logger.error(f"Error in notification handler: {e}")
    
    def _setup_default_rules(self):
        """Setup default alert rules."""
# High error rate rule
        self.add_alert_rule(AlertRule(
            id="high_error_rate",
            name="High Error Rate",
            severity=AlertSeverity.ERROR,
            condition="any(provider.get('error_rate', 0) > 10 for provider in list(metrics.get('providers', {}).values()))",
            message_template="High error rate detected: {metrics}",
            cooldown_minutes=10
        ))
        
        # Provider down rule
        self.add_alert_rule(AlertRule(
            id="provider_down",
            name="Provider Down",
            severity=AlertSeverity.CRITICAL,
            condition="any(provider_status.get('status') == 'unhealthy' for provider_status in list(health.get('provider_health', {}).values()))",
            message_template="Provider is unhealthy: {health}",
            cooldown_minutes=5
        ))
        
        # High response time rule
        self.add_alert_rule(AlertRule(
            id="high_response_time",
            name="High Response Time",
            severity=AlertSeverity.WARNING,
            condition="any(provider.get('average_response_time', 0) > 5.0 for provider in list(metrics.get('providers', {}).values()))",
            message_template="High response time detected: {metrics}",
            cooldown_minutes=15
        ))
        
        # System resource rule
        self.add_alert_rule(AlertRule(
            id="high_resource_usage",
            name="High Resource Usage",
            severity=AlertSeverity.WARNING,
            condition="metrics.get('system', {}).get('cpu_usage', 0) > 80 or metrics.get('system', {}).get('memory_usage', 0) > 85",
            message_template="High system resource usage: {metrics[system]}",
            cooldown_minutes=10
        ))


class NotificationHandlers:
    """Built-in notification handlers."""
    
    @staticmethod
    def console_logger(alert: Alert):
        """Simple console logger for alerts."""
        timestamp = alert.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        provider_info = f" [{alert.provider}]" if alert.provider else ""
        print(f"[{timestamp}] {alert.severity.value.upper()}{provider_info}: {alert.title} - {alert.message}")
    
    @staticmethod
    def file_logger(filepath: str):
        """Create a file logger handler."""
        def handler(alert: Alert):
            with open(filepath, 'a') as f:
                timestamp = alert.timestamp.isoformat()
                provider_info = f" [{alert.provider}]" if alert.provider else ""
                f.write(f"[{timestamp}] {alert.severity.value.upper()}{provider_info}: {alert.title} - {alert.message}\n")
        return handler
    
    @staticmethod
    def email_notifier(smtp_config: Dict[str, Any]):
        """Create email notification handler."""
        def handler(alert: Alert):
            try:
                if MimeMultipart and MimeText:
                    # Traditional email creation
                    msg = MimeMultipart()
                    msg['From'] = smtp_config['from']
                    msg['To'] = ', '.join(smtp_config['to'])
                    msg['Subject'] = f"[{alert.severity.value.upper()}] {alert.title}"
                    
                    body = f"""
Alert Details:
- Severity: {alert.severity.value.upper()}
- Title: {alert.title}
- Provider: {alert.provider or 'N/A'}
- Time: {alert.timestamp.strftime("%Y-%m-%d %H:%M:%S")}
- Message: {alert.message}

Metadata: {json.dumps(alert.metadata, indent=2)}
                    """
                    
                    msg.attach(MimeText(body, 'plain'))
                else:
                    # Python 3.13+ compatibility using EmailMessage
                    from email.message import EmailMessage
                    msg = EmailMessage()
                    msg['From'] = smtp_config['from']
                    msg['To'] = ', '.join(smtp_config['to'])
                    msg['Subject'] = f"[{alert.severity.value.upper()}] {alert.title}"
                    
                    body = f"""
Alert Details:
- Severity: {alert.severity.value.upper()}
- Title: {alert.title}
- Provider: {alert.provider or 'N/A'}
- Time: {alert.timestamp.strftime("%Y-%m-%d %H:%M:%S")}
- Message: {alert.message}

Metadata: {json.dumps(alert.metadata, indent=2)}
                    """
                    
                    msg.set_content(body)
                
                with smtplib.SMTP(smtp_config['host'], smtp_config['port']) as server:
                    if smtp_config.get('use_tls'):
                        server.starttls()
                    if smtp_config.get('username'):
                        server.login(smtp_config['username'], smtp_config['password'])
                    server.send_message(msg)
                    
            except Exception as e:
                logging.error(f"Failed to send email alert: {e}")
        
        return handler
    
    @staticmethod
    def webhook_notifier(webhook_url: str):
        """Create webhook notification handler."""
        import requests
        
        def handler(alert: Alert):
            try:
                payload = {
                    'alert_id': alert.id,
                    'severity': alert.severity.value,
                    'title': alert.title,
                    'message': alert.message,
                    'provider': alert.provider,
                    'timestamp': alert.timestamp.isoformat(),
                    'metadata': alert.metadata
                }
                
                requests.post(webhook_url, json=payload, timeout=10)
            except Exception as e:
                logging.error(f"Failed to send webhook alert: {e}")
        
        return handler