"""
Provider Selection Panel for Web UI

This module provides a dedicated panel for selecting LLM and embedding providers
with real-time cost information and model specifications.
"""

import dash_bootstrap_components as dbc
from dash import html, dcc, Input, Output, State, callback_context
import yaml
from pathlib import Path
from typing import Dict, List, Any

# Load configuration
CONFIG_PATH = Path(__file__).parent.parent.parent / "config" / "llm_providers.yaml"


def load_provider_config() -> Dict:
    """Load provider configuration from YAML."""
    try:
        with open(CONFIG_PATH) as f:
            return yaml.safe_load(f)
    except Exception as e:
        print(f"Error loading provider config: {e}")
        return {}


def get_provider_models(provider_name: str, config: Dict) -> List[str]:
    """Get available models for a provider."""
    try:
        models = config.get("providers", {}).get(provider_name, {}).get("models", {})
        return list(models.keys())
    except Exception:
        return []


def get_model_info(provider_name: str, model_name: str, config: Dict) -> Dict:
    """Get information about a specific model."""
    try:
        model_info = (
            config.get("providers", {})
            .get(provider_name, {})
            .get("models", {})
            .get(model_name, {})
        )
        return model_info
    except Exception:
        return {}


def get_embedding_models(provider_name: str, config: Dict) -> List[str]:
    """Get available embedding models for a provider."""
    try:
        models = config.get("embeddings", {}).get(provider_name, {}).get("models", {})
        return list(models.keys())
    except Exception:
        return []


def get_embedding_info(provider_name: str, model_name: str, config: Dict) -> Dict:
    """Get information about a specific embedding model."""
    try:
        model_info = (
            config.get("embeddings", {})
            .get(provider_name, {})
            .get("models", {})
            .get(model_name, {})
        )
        return model_info
    except Exception:
        return {}


def create_provider_selection_card() -> dbc.Card:
    """
    Create the LLM provider selection card.
    
    Returns:
        dbc.Card component with provider and model selection
    """
    config = load_provider_config()
    providers = ["openai", "chutes"]
    
    return dbc.Card(
        dbc.CardBody([
            html.H5("LLM Provider Selection", className="mb-3"),
            html.Hr(),
            
            # Provider selector
            dbc.Row([
                dbc.Col([
                    dbc.Label("Select Provider:", className="fw-bold"),
                    dcc.Dropdown(
                        id="provider-dropdown",
                        options=[
                            {"label": f"OpenAI", "value": "openai"},
                            {"label": f"Chutes.ai", "value": "chutes"},
                        ],
                        value="openai",
                        clearable=False,
                        className="mb-2"
                    ),
                ], width=12),
            ]),
            
            # Model selector
            dbc.Row([
                dbc.Col([
                    dbc.Label("Select Model:", className="fw-bold"),
                    dcc.Dropdown(
                        id="llm-model-dropdown",
                        options=[],
                        value=None,
                        clearable=False,
                        className="mb-2"
                    ),
                ], width=12),
            ]),
            
            # Model information display
            dbc.Row([
                dbc.Col([
                    html.Div(
                        id="llm-model-info",
                        className="alert alert-info mt-2",
                        style={"display": "none"}
                    ),
                ], width=12),
            ]),
        ]),
        className="mb-3"
    )


def create_embedding_selection_card() -> dbc.Card:
    """
    Create the embedding provider selection card.
    
    Returns:
        dbc.Card component with embedding provider and model selection
    """
    return dbc.Card(
        dbc.CardBody([
            html.H5("Embedding Provider Selection", className="mb-3"),
            html.Hr(),
            
            # Embedding provider selector
            dbc.Row([
                dbc.Col([
                    dbc.Label("Select Embedding Provider:", className="fw-bold"),
                    dcc.Dropdown(
                        id="embedding-provider-dropdown",
                        options=[
                            {"label": "OpenAI", "value": "openai"},
                            {"label": "Chutes.ai", "value": "chutes"},
                        ],
                        value="openai",
                        clearable=False,
                        className="mb-2"
                    ),
                ], width=12),
            ]),
            
            # Embedding model selector
            dbc.Row([
                dbc.Col([
                    dbc.Label("Select Embedding Model:", className="fw-bold"),
                    dcc.Dropdown(
                        id="embedding-model-dropdown",
                        options=[],
                        value=None,
                        clearable=False,
                        className="mb-2"
                    ),
                ], width=12),
            ]),
            
            # Embedding model information display
            dbc.Row([
                dbc.Col([
                    html.Div(
                        id="embedding-model-info",
                        className="alert alert-info mt-2",
                        style={"display": "none"}
                    ),
                ], width=12),
            ]),
            
            # Cost comparison
            dbc.Row([
                dbc.Col([
                    html.Div(
                        id="cost-comparison-info",
                        className="alert alert-success mt-2",
                        style={"display": "none"}
                    ),
                ], width=12),
            ]),
        ]),
        className="mb-3"
    )


def create_provider_status_card() -> dbc.Card:
    """Create a card showing current provider configuration."""
    return dbc.Card(
        dbc.CardBody([
            html.H5("Current Configuration", className="mb-3"),
            html.Hr(),
            
            dbc.Row([
                dbc.Col([
                    html.Div(id="provider-status-display"),
                ], width=12),
            ]),
            
            dbc.Row([
                dbc.Col([
                    dbc.Button(
                        "Apply Configuration",
                        id="apply-provider-btn",
                        color="success",
                        className="mt-3",
                        style={"width": "100%"}
                    ),
                ], width=12),
            ]),
        ]),
        className="mb-3"
    )


def create_full_provider_panel() -> html.Div:
    """Create complete provider selection panel with all components."""
    return html.Div([
        dbc.Container([
            dbc.Row([
                dbc.Col([
                    create_provider_selection_card(),
                ], width=12, lg=6),
                dbc.Col([
                    create_embedding_selection_card(),
                ], width=12, lg=6),
            ]),
            dbc.Row([
                dbc.Col([
                    create_provider_status_card(),
                ], width=12),
            ]),
        ], fluid=True),
    ], id="provider-panel")
