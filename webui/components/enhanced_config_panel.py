"""
Enhanced configuration panel for the web UI with multi-provider support.

This module provides an enhanced configuration panel that supports multiple LLM providers
through the provider abstraction layer, while maintaining the existing UI design and
user experience.
"""

import dash_bootstrap_components as dbc
from dash import html, dcc, Input, Output, State, callback_context
from datetime import datetime
from typing import Dict, List, Any
from tradingagents.dataflows.llm_config import get_llm_config
from tradingagents.providers.registry import ProviderRegistry


def create_model_dropdown(dropdown_id: str, model_type: str) -> dbc.Select:
    """
    Create model dropdown with provider support.
    
    Args:
        dropdown_id: ID for the dropdown component
        model_type: "quick_think" or "deep_think"
        
    Returns:
        dbc.Select component with provider-aware model options
    """
    try:
        llm_config = get_llm_config()
        models_data = llm_config.get_all_available_models()
        
        options = []
        
        # Add models from all providers
        for provider_name, provider_models in models_data.items():
            models = provider_models.get(model_type, [])
            for model in models:
                display_name = f"{provider_name.upper()} - {model}"
                value = f"{provider_name}:{model}"
                options.append({"label": display_name, "value": value})
        
        # Fallback to OpenAI models if no models available
        if not options:
            if model_type == "quick_think":
                options = [
                    {"label": "OpenAI - gpt-4o-mini", "value": "openai:gpt-4o-mini"},
                    {"label": "OpenAI - gpt-5-nano", "value": "openai:gpt-5-nano"},
                ]
            else:
                options = [
                    {"label": "OpenAI - o3-mini", "value": "openai:o3-mini"},
                    {"label": "OpenAI - gpt-5", "value": "openai:gpt-5"},
                ]
        
        # Set default value
        default_value = llm_config.get_default_model(model_type)
        
        return dbc.Select(
            id=dropdown_id,
            options=options,
            value=default_value,
            className="mb-2"
        )
        
    except Exception as e:
        # Return basic dropdown on error
        return dbc.Select(
            id=dropdown_id,
            options=[
                {"label": "OpenAI - gpt-4o-mini", "value": "openai:gpt-4o-mini"},
            ],
            value="openai:gpt-4o-mini",
            className="mb-2"
        )


def create_provider_selector(selector_id: str) -> dbc.Select:
    """
    Create provider selector dropdown.
    
    Args:
        selector_id: ID for the selector component
        
    Returns:
        dbc.Select component with provider options
    """
    try:
        providers = ProviderRegistry.list_providers()
        options = [
            {"label": provider.upper(), "value": provider}
            for provider in providers
        ]
        
        # Get current default provider
        llm_config = get_llm_config()
        default_provider = llm_config.get_default_provider()
        
        return dbc.Select(
            id=selector_id,
            options=options,
            value=default_provider,
            className="mb-2"
        )
        
    except Exception as e:
        # Return basic selector on error
        return dbc.Select(
            id=selector_id,
            options=[
                {"label": "OpenAI", "value": "openai"},
            ],
            value="openai",
            className="mb-2"
        )


def create_provider_status_card() -> dbc.Card:
    """
    Create a card showing provider status information.
    
    Returns:
        dbc.Card component with provider status
    """
    return dbc.Card(
        dbc.CardBody([
            html.H5("Provider Status", className="mb-3"),
            html.Div(id="provider-status-content"),
            dbc.Button(
                "Refresh Status",
                id="refresh-status-btn",
                color="primary",
                size="sm",
                className="mt-2"
            )
        ]),
        className="mb-3"
    )


def create_advanced_settings_card() -> dbc.Card:
    """
    Create a card with advanced LLM settings.
    
    Returns:
        dbc.Card component with advanced settings
    """
    return dbc.Card(
        dbc.CardBody([
            html.H5("Advanced Settings", className="mb-3"),
            
            # Temperature setting
            dbc.Label("Temperature:", html_for="temperature-slider"),
            dcc.Slider(
                id="temperature-slider",
                min=0.0,
                max=2.0,
                step=0.1,
                value=0.7,
                marks={0: "Focused", 1: "Balanced", 2: "Creative"},
                tooltip="Controls randomness in responses"
            ),
            
            # Max tokens setting
            dbc.Label("Max Tokens:", html_for="max-tokens-input"),
            dbc.Input(
                id="max-tokens-input",
                type="number",
                value=2048,
                min=1,
                max=32768,
                className="mb-2"
            ),
            
            # Retry attempts
            dbc.Label("Retry Attempts:", html_for="retry-attempts-input"),
            dbc.Input(
                id="retry-attempts-input",
                type="number",
                value=3,
                min=1,
                max=10,
                className="mb-2"
            ),
            
            # Timeout setting
            dbc.Label("Timeout (seconds):", html_for="timeout-input"),
            dbc.Input(
                id="timeout-input",
                type="number",
                value=60,
                min=10,
                max=300,
                className="mb-2"
            ),
            
            # Save settings button
            dbc.Button(
                "Save Settings",
                id="save-settings-btn",
                color="success",
                className="mt-3"
            )
        ]),
        className="mb-3"
    )


def create_config_panel():
    """
    Create the enhanced configuration panel for the web UI.
    
    Returns:
        dbc.Card component with all configuration options
    """
    return dbc.Card(
        dbc.CardBody([
            html.H4("Analysis Configuration", className="mb-3"),
            html.Hr(),
            
            # Ticker input
            dbc.Row([
                dbc.Col([
                    dbc.Input(
                        id="ticker-input",
                        type="text",
                        placeholder="Enter stock symbols (e.g., AAPL,NVDA)",
                        value="NVDA, AMD, TSLA",
                        className="mb-2"
                    ),
                ], width=12),
            ]),
            
            # Analyst selection
            html.H5("Select Analysts:", className="mt-3"),
            dbc.Row([
                dbc.Col([
                    dbc.Checkbox(id="analyst-market", label="Market Analyst", value=True, className="mb-2"),
                ], width=6),
                dbc.Col([
                    dbc.Checkbox(id="analyst-social", label="Social Media Analyst", value=True, className="mb-2"),
                ], width=6),
            ]),
            dbc.Row([
                dbc.Col([
                    dbc.Checkbox(id="analyst-news", label="News Analyst", value=True, className="mb-2"),
                ], width=6),
                dbc.Col([
                    dbc.Checkbox(id="analyst-fundamentals", label="Fundamentals Analyst", value=True, className="mb-2"),
                ], width=6),
            ]),
            dbc.Row([
                dbc.Col([
                    dbc.Checkbox(id="analyst-macro", label="Macro Analyst", value=True, className="mb-2"),
                ], width=6),
                dbc.Col([
                    # Empty column for alignment
                ], width=6),
            ]),
            
            # LLM Model selection
            html.H5("LLM Model Selection", className="mt-3"),
            
            # Quick Thinker Model
            dbc.Label("Quick Thinker Model:", html_for="quick-llm"),
            create_model_dropdown("quick-llm", "quick_think"),
            
            # Deep Thinker Model
            dbc.Label("Deep Thinker Model:", html_for="deep-llm"),
            create_model_dropdown("deep-llm", "deep_think"),
            
            # Provider selection
            html.H5("Provider Settings", className="mt-3"),
            dbc.Row([
                dbc.Col([
                    dbc.Label("Default Provider:", html_for="default-provider"),
                    create_provider_selector("default-provider"),
                ], width=6),
                dbc.Col([
                    dbc.Label("Embedding Provider:", html_for="embedding-provider"),
                    create_provider_selector("embedding-provider"),
                ], width=6),
            ]),
            
            # Advanced settings toggle
            dbc.Button(
                "Advanced Settings",
                id="advanced-settings-toggle",
                color="secondary",
                size="sm",
                className="mt-3 mb-3"
            ),
            
            # Advanced settings (initially hidden)
            html.Div(id="advanced-settings-container", style={"display": "none"}),
            
            # Dynamic Start/Stop button
            html.Div(id="control-button-container", children=[
                dbc.Button(
                    "Start Analysis",
                    id="start-analysis-btn",
                    color="success",
                    size="lg",
                    className="mt-3"
                )
            ])
        ])
    )


def create_model_comparison_modal() -> dbc.Modal:
    """
    Create a modal for comparing available models.
    
    Returns:
        dbc.Modal component with model comparison table
    """
    return dbc.Modal([
        dbc.ModalHeader(dbc.ModalTitle("Model Comparison")),
        dbc.ModalBody([
            html.Div(id="model-comparison-content"),
            html.P(
                "Compare features and capabilities of available models across providers.",
                className="text-muted mt-2"
            )
        ]),
        dbc.ModalFooter([
            dbc.Button("Close", id="close-comparison-modal", className="ms-auto")
        ])
    ], id="model-comparison-modal", size="lg", is_open=False)


def create_provider_config_modal() -> dbc.Modal:
    """
    Create a modal for configuring provider settings.
    
    Returns:
        dbc.Modal component with provider configuration form
    """
    return dbc.Modal([
        dbc.ModalHeader(dbc.ModalTitle("Provider Configuration")),
        dbc.ModalBody([
            html.Div(id="provider-config-content")
        ]),
        dbc.ModalFooter([
            dbc.Button("Cancel", id="cancel-provider-config", color="secondary"),
            dbc.Button("Save", id="save-provider-config", color="primary")
        ])
    ], id="provider-config-modal", size="md", is_open=False)


def get_provider_status_display() -> List[html.Div]:
    """
    Get provider status display components.
    
    Returns:
        List of html.Div components showing provider status
    """
    try:
        llm_config = get_llm_config()
        providers = llm_config.list_configured_providers()
        default_provider = llm_config.get_default_provider()
        
        status_items = []
        
        for provider in providers:
            # Test connection
            try:
                provider_instance = llm_config.get_provider_instance(provider)
                is_connected = provider_instance.test_connection()
                status_icon = "🟢" if is_connected else "🔴"
                status_text = "Connected" if is_connected else "Disconnected"
                status_color = "success" if is_connected else "danger"
            except Exception:
                status_icon = "🔴"
                status_text = "Error"
                status_color = "danger"
            
            # Default provider indicator
            default_badge = dbc.Badge("DEFAULT", color="primary") if provider == default_provider else ""
            
            status_items.append(
                html.Div([
                    html.Span(f"{status_icon} {provider.upper()}", className="me-2"),
                    default_badge,
                    html.Span(status_text, className=f"text-{status_color}")
                ], className="d-flex align-items-center mb-2")
            )
        
        return status_items
        
    except Exception as e:
        return [html.Div(f"Error loading provider status: {e}", className="text-danger")]


def get_model_info_display(model: str) -> html.Div:
    """
    Get model information display.
    
    Args:
        model: Model string in format "provider:model"
        
    Returns:
        html.Div component with model information
    """
    try:
        if ":" not in model:
            return html.Div("Invalid model format", className="text-warning")
        
        provider, model_name = model.split(":", 1)
        llm_config = get_llm_config()
        
        # Get provider info
        provider_info = llm_config.get_provider_info(provider)
        
        # Find model in provider's model list
        model_info = None
        for model_list in provider_info.get("models", {}).values():
            for m in model_list:
                if m.get("name") == model_name:
                    model_info = m
                    break
            if model_info:
                break
        
        if not model_info:
            return html.Div(f"Model information not found for {model}", className="text-warning")
        
        return html.Div([
            html.H6(f"{provider.upper()} - {model_name}"),
            html.P(model_info.get("description", "No description available")),
            html.Small([
                html.Span(f"Type: {model_info.get('model_type', 'Unknown')} | "),
                html.Span(f"Max Tokens: {model_info.get('max_tokens', 'Unknown')}"),
                html.Br(),
                html.Span(f"Cost: ${model_info.get('cost_per_1k_tokens', 0):.4f} per 1K tokens")
            ], className="text-muted")
        ])
        
    except Exception as e:
        return html.Div(f"Error loading model info: {e}", className="text-danger")


def create_provider_config_form(provider: str) -> html.Div:
    """
    Create provider configuration form.
    
    Args:
        provider: Provider name
        
    Returns:
        html.Div component with configuration form
    """
    try:
        llm_config = get_llm_config()
        provider_config = llm_config.get_provider_config(provider)
        
        form_fields = []
        
        # API Key field
        form_fields.append(
            dbc.FormGroup([
                dbc.Label("API Key:", html_for=f"api-key-{provider}"),
                dbc.Input(
                    id=f"api-key-{provider}",
                    type="password",
                    value=provider_config.get("api_key", ""),
                    placeholder=f"Enter {provider.upper()} API key"
                )
            ])
        )
        
        # Base URL field (if applicable)
        if provider in ["openai", "chutes"]:
            form_fields.append(
                dbc.FormGroup([
                    dbc.Label("Base URL:", html_for=f"base-url-{provider}"),
                    dbc.Input(
                        id=f"base-url-{provider}",
                        type="url",
                        value=provider_config.get("base_url", ""),
                        placeholder=f"Enter {provider.upper()} base URL (optional)"
                    )
                ])
            )
        
        return html.Div(form_fields)
        
    except Exception as e:
        return html.Div(f"Error creating config form: {e}", className="text-danger")