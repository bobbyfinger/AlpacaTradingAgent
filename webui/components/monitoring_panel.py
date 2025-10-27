"""
Monitoring panel component for the Web UI.
"""

import dash
from dash import html, dcc, Input, Output, State, callback, dash_table
from dash.dash_table import FormatTemplate
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List

from webui.config.constants import COLORS


def create_monitoring_panel():
    """Create the monitoring panel component."""
    
    return dbc.Card([
        dbc.CardHeader([
            html.H4("System Monitoring", className="mb-0"),
            dbc.Button(
                "Refresh",
                id="monitoring-refresh-btn",
                color="primary",
                size="sm",
                className="ms-auto"
            )
        ], className="d-flex justify-content-between align-items-center"),
        
        dbc.CardBody([
            # System Overview
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5("System Status", className="card-title"),
                            html.Div(id="system-status-overview")
                        ])
                    ], color="dark", outline=True)
                ], width=12),
            ], className="mb-3"),
            
            # Metrics Cards
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H6("Total Requests", className="card-title text-muted"),
                            html.H3(id="total-requests-metric", className="text-primary")
                        ])
                    ], color="light", outline=True)
                ], width=3),
                
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H6("Success Rate", className="card-title text-muted"),
                            html.H3(id="success-rate-metric", className="text-success")
                        ])
                    ], color="light", outline=True)
                ], width=3),
                
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H6("Active Alerts", className="card-title text-muted"),
                            html.H3(id="active-alerts-metric", className="text-warning")
                        ])
                    ], color="light", outline=True)
                ], width=3),
                
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H6("System Uptime", className="card-title text-muted"),
                            html.H3(id="system-uptime-metric", className="text-info")
                        ])
                    ], color="light", outline=True)
                ], width=3),
            ], className="mb-4"),
            
            # Charts Section
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("Provider Performance"),
                        dbc.CardBody([
                            dcc.Graph(id="provider-performance-chart")
                        ])
                    ])
                ], width=6),
                
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("System Resources"),
                        dbc.CardBody([
                            dcc.Graph(id="system-resources-chart")
                        ])
                    ])
                ], width=6),
            ], className="mb-4"),
            
            # Health Status Table
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("Provider Health Status"),
                        dbc.CardBody([
                            html.Div(id="health-status-table")
                        ])
                    ])
                ], width=12),
            ], className="mb-4"),
            
            # Recent Alerts
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("Recent Alerts"),
                        dbc.CardBody([
                            html.Div(id="recent-alerts-list")
                        ])
                    ])
                ], width=12),
            ]),
            
            # Store for monitoring data
            dcc.Store(id="monitoring-data-store"),
            
            # Auto-refresh interval
            dcc.Interval(
                id="monitoring-auto-refresh",
                interval=30*1000,  # 30 seconds
                n_intervals=0
            )
        ])
    ], className="mb-4")


# Callbacks for monitoring panel
@callback(
    [
        Output("monitoring-data-store", "data"),
        Output("system-status-overview", "children"),
        Output("total-requests-metric", "children"),
        Output("success-rate-metric", "children"),
        Output("active-alerts-metric", "children"),
        Output("system-uptime-metric", "children")
    ],
    [
        Input("monitoring-refresh-btn", "n_clicks"),
        Input("monitoring-auto-refresh", "n_intervals")
    ],
    prevent_initial_call=False
)
def update_monitoring_data(refresh_clicks, intervals):
    """Update monitoring data."""
    try:
        # Import here to avoid circular imports
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        
        from tradingagents.monitoring.integration import get_monitoring_integration
        
        integration = get_monitoring_integration()
        monitoring_data = integration.get_monitoring_summary()
        
        # Extract key metrics
        performance = monitoring_data.get('performance_metrics', {})
        system_health = monitoring_data.get('system_health', {})
        alert_stats = monitoring_data.get('alert_statistics', {})
        
        total_requests = performance.get('total_requests', 0)
        total_successful = performance.get('total_successful', 0)
        total_failed = performance.get('total_failed', 0)
        success_rate = (total_successful / max(total_requests, 1)) * 100
        active_alerts = alert_stats.get('total_active', 0)
        system_uptime = system_health.get('overall_uptime', 0)
        
        # Create system status overview
        status_color = "success" if system_health.get('status') == 'healthy' else "warning" if system_health.get('status') == 'degraded' else "danger"
        status_text = system_health.get('status', 'unknown').title()
        
        system_status = dbc.Alert([
            html.H5(f"System Status: {status_text}", className="alert-heading"),
            html.P(f"Overall Uptime: {system_uptime:.1f}%"),
            html.P(f"Healthy Providers: {len(system_health.get('healthy_providers', []))}/{len(system_health.get('provider_health', {}))}")
        ], color=status_color, dismissable=False)
        
        return (
            monitoring_data,
            system_status,
            f"{total_requests:,}",
            f"{success_rate:.1f}%",
            f"{active_alerts}",
            f"{system_uptime:.1f}%"
        )
        
    except Exception as e:
        # Return fallback data if monitoring is not available
        fallback_data = {
            'monitoring_active': False,
            'error': str(e)
        }
        
        system_status = dbc.Alert([
            html.H5("Monitoring Unavailable", className="alert-heading"),
            html.P(f"Error: {str(e)}")
        ], color="warning", dismissable=False)
        
        return (
            fallback_data,
            system_status,
            "N/A",
            "N/A",
            "N/A",
            "N/A"
        )


@callback(
    Output("provider-performance-chart", "figure"),
    Input("monitoring-data-store", "data")
)
def update_provider_performance_chart(monitoring_data):
    """Update provider performance chart."""
    if not monitoring_data or monitoring_data.get('error'):
        return go.Figure().add_annotation(
            text="No monitoring data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
    
    try:
        performance = monitoring_data.get('performance_metrics', {})
        providers = performance.get('providers', {})
        
        if not providers:
            return go.Figure().add_annotation(
                text="No provider data available",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )
        
        provider_names = list(providers.keys())
        success_rates = [providers[p].get('success_rate', 0) for p in provider_names]
        avg_response_times = [providers[p].get('average_response_time', 0) for p in provider_names]
        
        # Create subplots
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('Success Rate (%)', 'Average Response Time (s)'),
            specs=[[{"type": "bar"}, {"type": "bar"}]]
        )
        
        # Success Rate
        fig.add_trace(
            go.Bar(x=provider_names, y=success_rates, name='Success Rate',
                   marker_color='green', showlegend=False),
            row=1, col=1
        )
        
        # Response Time
        fig.add_trace(
            go.Bar(x=provider_names, y=avg_response_times, name='Response Time',
                   marker_color='blue', showlegend=False),
            row=1, col=2
        )
        
        fig.update_layout(
            title="Provider Performance",
            height=300,
            showlegend=False,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)'
        )
        
        return fig
        
    except Exception as e:
        return go.Figure().add_annotation(
            text=f"Error creating chart: {str(e)}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )


@callback(
    Output("system-resources-chart", "figure"),
    Input("monitoring-data-store", "data")
)
def update_system_resources_chart(monitoring_data):
    """Update system resources chart."""
    if not monitoring_data or monitoring_data.get('error'):
        return go.Figure().add_annotation(
            text="No monitoring data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
    
    try:
        performance = monitoring_data.get('performance_metrics', {})
        system_metrics = performance.get('system', {})
        
        if not system_metrics:
            return go.Figure().add_annotation(
                text="No system metrics available",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )
        
        # Create gauge charts for system resources
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('CPU Usage (%)', 'Memory Usage (%)',
                          'Disk Usage (%)', 'Active Threads'),
            specs=[[{"type": "indicator"}, {"type": "indicator"}],
                   [{"type": "indicator"}, {"type": "indicator"}]]
        )
        
        # CPU Usage
        fig.add_trace(
            go.Indicator(
                mode="gauge+number",
                value=system_metrics.get('cpu_usage', 0),
                domain={'x': [0, 0.5], 'y': [0.5, 1]},
                title={'text': "CPU"},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 50], 'color': "lightgray"},
                        {'range': [50, 80], 'color': "yellow"},
                        {'range': [80, 100], 'color': "red"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 90
                    }
                }
            ),
            row=1, col=1
        )
        
        # Memory Usage
        fig.add_trace(
            go.Indicator(
                mode="gauge+number",
                value=system_metrics.get('memory_usage', 0),
                domain={'x': [0.5, 1], 'y': [0.5, 1]},
                title={'text': "Memory"},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkgreen"},
                    'steps': [
                        {'range': [0, 50], 'color': "lightgray"},
                        {'range': [50, 85], 'color': "yellow"},
                        {'range': [85, 100], 'color': "red"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 95
                    }
                }
            ),
            row=1, col=2
        )
        
        # Disk Usage
        fig.add_trace(
            go.Indicator(
                mode="gauge+number",
                value=system_metrics.get('disk_usage', 0),
                domain={'x': [0, 0.5], 'y': [0, 0.5]},
                title={'text': "Disk"},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkorange"},
                    'steps': [
                        {'range': [0, 70], 'color': "lightgray"},
                        {'range': [70, 90], 'color': "yellow"},
                        {'range': [90, 100], 'color': "red"}
                    ]
                }
            ),
            row=2, col=1
        )
        
        # Active Threads
        fig.add_trace(
            go.Indicator(
                mode="number+gauge",
                value=system_metrics.get('active_threads', 0),
                domain={'x': [0.5, 1], 'y': [0, 0.5]},
                title={'text': "Threads"},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "purple"}
                }
            ),
            row=2, col=2
        )
        
        fig.update_layout(
            title="System Resources",
            height=400,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)'
        )
        
        return fig
        
    except Exception as e:
        return go.Figure().add_annotation(
            text=f"Error creating chart: {str(e)}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )


@callback(
    Output("health-status-table", "children"),
    Input("monitoring-data-store", "data")
)
def update_health_status_table(monitoring_data):
    """Update health status table."""
    if not monitoring_data or monitoring_data.get('error'):
        return html.P("No health data available", className="text-muted")
    
    try:
        system_health = monitoring_data.get('system_health', {})
        provider_health = system_health.get('provider_health', {})
        
        if not provider_health:
            return html.P("No provider health data available", className="text-muted")
        
        # Create table data
        table_data = []
        for provider_name, health in provider_health.items():
            status = health.get('status', 'unknown')
            status_color = {
                'healthy': 'success',
                'degraded': 'warning',
                'unhealthy': 'danger',
                'unknown': 'secondary'
            }.get(status, 'secondary')
            
            table_data.append({
                'Provider': provider_name,
                'Status': dbc.Badge(status.title(), color=status_color),
                'Response Time': f"{health.get('response_time', 0):.2f}s" if health.get('response_time') else 'N/A',
                'Uptime': f"{health.get('uptime', 0):.1f}%",
                'Failures': health.get('consecutive_failures', 0)
            })
        
        # Create DataTable
        return dash_table.DataTable(
            data=[{
                'Provider': row['Provider'],
                'Status': row['Status'],
                'Response Time': row['Response Time'],
                'Uptime': row['Uptime'],
                'Failures': row['Failures']
            } for row in table_data],
            columns=[
                {'name': 'Provider', 'id': 'Provider'},
                {'name': 'Status', 'id': 'Status', 'presentation': 'markdown'},
                {'name': 'Response Time', 'id': 'Response Time'},
                {'name': 'Uptime', 'id': 'Uptime'},
                {'name': 'Failures', 'id': 'Failures'}
            ],
            style_cell={
                'background-color': 'rgb(30, 30, 30)',
                'color': 'white',
                'textAlign': 'left'
            },
            style_header={
                'background-color': 'rgb(50, 50, 50)',
                'fontWeight': 'bold'
            },
            style_data_conditional=[
                {
                    'if': {'row_index': 'odd'},
                    'background-color': 'rgb(40, 40, 40)'
                }
            ],
            page_size=10
        )
        
    except Exception as e:
        return html.P(f"Error creating health table: {str(e)}", className="text-danger")


@callback(
    Output("recent-alerts-list", "children"),
    Input("monitoring-data-store", "data")
)
def update_recent_alerts_list(monitoring_data):
    """Update recent alerts list."""
    if not monitoring_data or monitoring_data.get('error'):
        return html.P("No alert data available", className="text-muted")
    
    try:
        active_alerts = monitoring_data.get('active_alerts', [])
        
        if not active_alerts:
            return html.P("No active alerts", className="text-success")
        
        alert_items = []
        for alert in active_alerts[:10]:  # Show last 10 alerts
            severity = alert.get('severity', 'info')
            severity_color = {
                'critical': 'danger',
                'error': 'warning',
                'warning': 'info',
                'info': 'secondary'
            }.get(severity, 'secondary')
            
            timestamp = alert.get('timestamp', '')
            if timestamp:
                try:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    formatted_time = dt.strftime('%H:%M:%S')
                except:
                    formatted_time = timestamp
            else:
                formatted_time = 'Unknown'
            
            alert_items.append(
                dbc.Alert([
                    html.Div([
                        html.Strong(alert.get('title', 'Unknown Alert')),
                        html.Br(),
                        html.Small(alert.get('message', '')),
                        html.Br(),
                        html.Small(f"Time: {formatted_time}", className="text-muted")
                    ])
                ], color=severity_color, dismissable=False, className="mb-2")
            )
        
        return alert_items
        
    except Exception as e:
        return html.P(f"Error creating alerts list: {str(e)}", className="text-danger")