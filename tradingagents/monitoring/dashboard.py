"""
Monitoring dashboard for LLM provider system.
"""

import json
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from dataclasses import asdict
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd


class MonitoringDashboard:
    """Creates monitoring dashboard visualizations."""
    
    def __init__(self, metrics_collector, health_checker, alert_manager):
        self.metrics_collector = metrics_collector
        self.health_checker = health_checker
        self.alert_manager = alert_manager
    
    def create_system_overview(self) -> Dict[str, Any]:
        """Create system overview dashboard data."""
        system_health = self.health_checker.get_system_health()
        metrics_summary = self.metrics_collector.get_performance_summary()
        alert_stats = self.alert_manager.get_alert_statistics()
        
        return {
            'system_status': {
                'overall_status': system_health.status.value,
                'overall_uptime': system_health.overall_uptime,
                'healthy_providers': len(system_health.healthy_providers),
                'total_providers': len(system_health.provider_health),
                'timestamp': system_health.timestamp.isoformat()
            },
            'performance_metrics': {
                'total_requests': metrics_summary['total_requests'],
                'total_successful': metrics_summary['total_successful'],
                'total_failed': metrics_summary['total_failed'],
                'success_rate': (metrics_summary['total_successful'] / max(metrics_summary['total_requests'], 1)) * 100
            },
            'alert_summary': alert_stats,
            'system_resources': metrics_summary['system']
        }
    
    def create_provider_performance_chart(self) -> Dict[str, Any]:
        """Create provider performance comparison chart."""
        metrics = self.metrics_collector.get_all_provider_metrics()
        
        if not metrics:
            return {'error': 'No provider metrics available'}
        
        providers = list(metrics.keys())
        success_rates = [metrics[p].success_rate for p in providers]
        avg_response_times = [metrics[p].average_response_time for p in providers]
        total_requests = [metrics[p].total_requests for p in providers]
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Success Rate (%)', 'Average Response Time (s)', 
                          'Total Requests', 'Error Rate (%)'),
            specs=[[{"type": "bar"}, {"type": "bar"}],
                   [{"type": "bar"}, {"type": "bar"}]]
        )
        
        # Success Rate
        fig.add_trace(
            go.Bar(x=providers, y=success_rates, name='Success Rate',
                   marker_color='green', showlegend=False),
            row=1, col=1
        )
        
        # Response Time
        fig.add_trace(
            go.Bar(x=providers, y=avg_response_times, name='Response Time',
                   marker_color='blue', showlegend=False),
            row=1, col=2
        )
        
        # Total Requests
        fig.add_trace(
            go.Bar(x=providers, y=total_requests, name='Total Requests',
                   marker_color='orange', showlegend=False),
            row=2, col=1
        )
        
        # Error Rate
        error_rates = [100 - sr for sr in success_rates]
        fig.add_trace(
            go.Bar(x=providers, y=error_rates, name='Error Rate',
                   marker_color='red', showlegend=False),
            row=2, col=2
        )
        
        fig.update_layout(
            title="Provider Performance Comparison",
            height=600,
            showlegend=False
        )
        
        return {
            'chart_data': fig.to_json(),
            'summary': {
                'providers': providers,
                'success_rates': success_rates,
                'avg_response_times': avg_response_times,
                'total_requests': total_requests,
                'error_rates': error_rates
            }
        }
    
    def create_response_time_timeline(self, hours: int = 24) -> Dict[str, Any]:
        """Create response time timeline chart."""
        recent_requests = self.metrics_collector.get_recent_requests(1000)
        
        if not recent_requests:
            return {'error': 'No recent requests available'}
        
        # Filter successful requests with response times
        successful_requests = [
            req for req in recent_requests
            if req.get('status') == 'success' and req.get('response_time')
        ]
        
        if not successful_requests:
            return {'error': 'No successful requests with response times'}
        
        # Create DataFrame for easier manipulation
        df = pd.DataFrame(successful_requests)
        df['timestamp'] = pd.to_datetime(df['end_time'], unit='s')
        df['hour'] = df['timestamp'].dt.floor('H')
        
        # Group by hour and provider
        hourly_data = df.groupby(['hour', 'provider'])['response_time'].mean().reset_index()
        
        # Create line chart
        fig = px.line(
            hourly_data, 
            x='hour', 
            y='response_time',
            color='provider',
            title=f'Average Response Time - Last {hours} Hours',
            labels={'response_time': 'Response Time (s)', 'hour': 'Time'}
        )
        
        fig.update_layout(
            xaxis_title="Time",
            yaxis_title="Response Time (s)",
            height=400
        )
        
        return {
            'chart_data': fig.to_json(),
            'summary': {
                'total_requests': len(successful_requests),
                'avg_response_time': df['response_time'].mean(),
                'min_response_time': df['response_time'].min(),
                'max_response_time': df['response_time'].max()
            }
        }
    
    def create_error_analysis_chart(self, hours: int = 24) -> Dict[str, Any]:
        """Create error analysis chart."""
        error_summary = self.metrics_collector.get_error_summary(hours)
        
        if not error_summary:
            return {'error': 'No errors in the specified time period'}
        
        # Prepare data for visualization
        providers = list(error_summary.keys())
        error_types = set()
        for provider_errors in error_summary.values():
            error_types.update(provider_errors.keys())
        
        error_types = list(error_types)
        
        # Create stacked bar chart
        fig = go.Figure()
        
        for error_type in error_types:
            counts = [error_summary[provider].get(error_type, 0) for provider in providers]
            fig.add_trace(
                go.Bar(
                    name=error_type,
                    x=providers,
                    y=counts
                )
            )
        
        fig.update_layout(
            title=f'Error Analysis - Last {hours} Hours',
            xaxis_title='Provider',
            yaxis_title='Error Count',
            barmode='stack',
            height=400
        )
        
        return {
            'chart_data': fig.to_json(),
            'summary': {
                'providers': providers,
                'error_types': error_types,
                'total_errors': sum(
                    sum(errors.values()) for errors in error_summary.values()
                )
            }
        }
    
    def create_system_resources_chart(self) -> Dict[str, Any]:
        """Create system resources usage chart."""
        system_metrics_history = self.metrics_collector.get_system_metrics_history(24)
        
        if not system_metrics_history:
            return {'error': 'No system metrics history available'}
        
        # Convert to DataFrame
        data = []
        for metrics in system_metrics_history:
            data.append({
                'timestamp': metrics.timestamp,
                'cpu_usage': metrics.cpu_usage,
                'memory_usage': metrics.memory_usage,
                'disk_usage': metrics.disk_usage,
                'active_threads': metrics.active_threads
            })
        
        df = pd.DataFrame(data)
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('CPU Usage (%)', 'Memory Usage (%)',
                          'Disk Usage (%)', 'Active Threads'),
            specs=[[{"type": "scatter"}, {"type": "scatter"}],
                   [{"type": "scatter"}, {"type": "scatter"}]]
        )
        
        # CPU Usage
        fig.add_trace(
            go.Scatter(x=df['timestamp'], y=df['cpu_usage'], 
                      mode='lines', name='CPU', showlegend=False),
            row=1, col=1
        )
        
        # Memory Usage
        fig.add_trace(
            go.Scatter(x=df['timestamp'], y=df['memory_usage'],
                      mode='lines', name='Memory', showlegend=False),
            row=1, col=2
        )
        
        # Disk Usage
        fig.add_trace(
            go.Scatter(x=df['timestamp'], y=df['disk_usage'],
                      mode='lines', name='Disk', showlegend=False),
            row=2, col=1
        )
        
        # Active Threads
        fig.add_trace(
            go.Scatter(x=df['timestamp'], y=df['active_threads'],
                      mode='lines', name='Threads', showlegend=False),
            row=2, col=2
        )
        
        fig.update_layout(
            title="System Resources Usage - Last 24 Hours",
            height=600
        )
        
        return {
            'chart_data': fig.to_json(),
            'summary': {
                'current_cpu': df['cpu_usage'].iloc[-1] if not df.empty else 0,
                'current_memory': df['memory_usage'].iloc[-1] if not df.empty else 0,
                'current_disk': df['disk_usage'].iloc[-1] if not df.empty else 0,
                'current_threads': df['active_threads'].iloc[-1] if not df.empty else 0
            }
        }
    
    def create_alert_timeline(self, hours: int = 24) -> Dict[str, Any]:
        """Create alert timeline chart."""
        alert_history = self.alert_manager.get_alert_history(hours)
        
        if not alert_history:
            return {'error': 'No alerts in the specified time period'}
        
        # Prepare data
        data = []
        for alert in alert_history:
            data.append({
                'timestamp': alert.timestamp,
                'severity': alert.severity.value,
                'provider': alert.provider or 'System',
                'title': alert.title,
                'resolved': alert.resolved
            })
        
        df = pd.DataFrame(data)
        
        # Create timeline
        fig = px.scatter(
            df,
            x='timestamp',
            y='provider',
            color='severity',
            symbol='resolved',
            title=f'Alert Timeline - Last {hours} Hours',
            labels={'timestamp': 'Time', 'provider': 'Provider/Component'},
            color_discrete_map={
                'critical': 'red',
                'error': 'orange',
                'warning': 'yellow',
                'info': 'blue'
            }
        )
        
        fig.update_layout(
            xaxis_title="Time",
            yaxis_title="Provider/Component",
            height=400
        )
        
        # Count alerts by severity
        severity_counts = df['severity'].value_counts().to_dict()
        
        return {
            'chart_data': fig.to_json(),
            'summary': {
                'total_alerts': len(alert_history),
                'severity_breakdown': severity_counts,
                'resolved_alerts': len([a for a in alert_history if a.resolved]),
                'active_alerts': len([a for a in alert_history if not a.resolved])
            }
        }
    
    def create_model_usage_chart(self) -> Dict[str, Any]:
        """Create model usage distribution chart."""
        metrics = self.metrics_collector.get_all_provider_metrics()
        
        if not metrics:
            return {'error': 'No provider metrics available'}
        
        # Aggregate model usage across all providers
        model_usage = {}
        for provider_metrics in metrics.values():
            for model, count in provider_metrics.model_usage.items():
                model_usage[model] = model_usage.get(model, 0) + count
        
        if not model_usage:
            return {'error': 'No model usage data available'}
        
        # Create pie chart
        models = list(model_usage.keys())
        counts = list(model_usage.values())
        
        fig = go.Figure(data=[go.Pie(
            labels=models,
            values=counts,
            title="Model Usage Distribution"
        )])
        
        fig.update_layout(height=400)
        
        return {
            'chart_data': fig.to_json(),
            'summary': {
                'total_model_requests': sum(counts),
                'unique_models': len(models),
                'most_used_model': max(model_usage.items(), key=lambda x: x[1])[0] if model_usage else None
            }
        }
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Get complete dashboard data."""
        return {
            'overview': self.create_system_overview(),
            'provider_performance': self.create_provider_performance_chart(),
            'response_timeline': self.create_response_time_timeline(),
            'error_analysis': self.create_error_analysis_chart(),
            'system_resources': self.create_system_resources_chart(),
            'alert_timeline': self.create_alert_timeline(),
            'model_usage': self.create_model_usage_chart(),
            'last_updated': datetime.now().isoformat()
        }
    
    def export_dashboard_data(self, filepath: str):
        """Export dashboard data to JSON file."""
        dashboard_data = self.get_dashboard_data()
        
        with open(filepath, 'w') as f:
            json.dump(dashboard_data, f, indent=2, default=str)
    
    def create_health_status_table(self) -> Dict[str, Any]:
        """Create health status table data."""
        system_health = self.health_checker.get_system_health()
        
        table_data = []
        for provider_name, health in system_health.provider_health.items():
            table_data.append({
                'provider': provider_name,
                'status': health.status.value,
                'last_check': health.last_check.isoformat() if health.last_check else None,
                'response_time': health.response_time,
                'uptime': health.uptime_percentage,
                'consecutive_failures': health.consecutive_failures,
                'error_message': health.error_message
            })
        
        return {
            'data': table_data,
            'summary': {
                'total_providers': len(table_data),
                'healthy_providers': len([h for h in table_data if h['status'] == 'healthy']),
                'unhealthy_providers': len([h for h in table_data if h['status'] == 'unhealthy']),
                'degraded_providers': len([h for h in table_data if h['status'] == 'degraded'])
            }
        }