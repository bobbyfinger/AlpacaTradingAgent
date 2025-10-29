"""
webui/components/config_panel.py - Configuration panel for the web UI.
"""

import dash_bootstrap_components as dbc
from dash import html, dcc
from datetime import datetime

def _create_llm_model_dropdown(dropdown_id: str, model_type: str):
    """
    Create a dynamic LLM model dropdown with all available providers.
    
    Args:
        dropdown_id: ID for the dropdown component
        model_type: "quick_think" or "deep_think"
    
    Returns:
        dbc.Select component with provider-aware model options
    """
    try:
        import yaml
        from pathlib import Path
        
        # Load config directly from YAML
        config_path = Path(__file__).parent.parent.parent / "config" / "llm_providers.yaml"
        
        options = []
        default_value = "gpt-5-nano" if model_type == "quick_think" else "gpt-5-mini"
        
        if config_path.exists():
            with open(config_path) as f:
                config = yaml.safe_load(f)
            
            # Extract models from providers
            if "providers" in config:
                for prov_name, prov_config in config["providers"].items():
                    if isinstance(prov_config, dict) and "models" in prov_config:
                        models = prov_config["models"]
                        if isinstance(models, dict):
                            for model_name in models.keys():
                                options.append(model_name)
        
        # Ensure we have options
        if not options:
            options = ["gpt-5-nano", "gpt-5-mini", "gpt-4o-mini", "gpt-4o"]
        
        return dbc.Select(
            id=dropdown_id,
            options=options,
            value=default_value if default_value in options else options[0],
            className="mb-2"
        )
        
    except Exception as e:
        # Fallback to basic dropdown if error
        print(f"Error creating LLM dropdown: {e}")
        return dbc.Select(
            id=dropdown_id,
            options=["gpt-5-nano", "gpt-5-mini", "gpt-4o", "gpt-4o-mini", "o3-mini"],
            value="gpt-5-nano",
            className="mb-2"
        )

def create_config_panel():
    """Create the configuration panel for the web UI."""
    return dbc.Card(
        dbc.CardBody([
            html.H4("Analysis Configuration", className="mb-3"),
            html.Hr(),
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
            html.H5("Research Depth:", className="mt-3"),
            # 50/50 split for research depth selection and information
            dbc.Row([
                dbc.Col([
                    dbc.RadioItems(
                        id="research-depth",
                        options=[
                            {"label": "Shallow", "value": "Shallow"},
                            {"label": "Medium", "value": "Medium"},
                            {"label": "Deep", "value": "Deep"},
                        ],
                        value="Shallow",
                        inline=False,
                        className="mb-3"
                    ),
                ], width=6),
                dbc.Col([
                    # Interactive research depth information
                    html.Div(id="research-depth-info", className="mb-3"),
                ], width=6),
            ]),
            # Execution Mode section removed - always use sequential execution
            html.H5("Trading Mode:", className="mt-3"),
            dbc.Row([
                dbc.Col([
                    dbc.Switch(
                        id="allow-shorts",
                        label="Allow Shorts (Trading Mode)",
                        value=False,
                        className="mb-2"
                    ),
                ], width=6),
                dbc.Col([
                    html.Div(id="trading-mode-info", className="mb-3"),
                ], width=6),
            ]),
            html.H5("Scheduling Configuration:", className="mt-3"),
            dbc.Row([
                dbc.Col([
                    dbc.Switch(
                        id="loop-enabled",
                        label="Enable Loop Mode",
                        value=False,
                        className="mb-2"
                    ),
                ], width=6),
                dbc.Col([
                    dbc.Label("Loop Interval (minutes)", className="mb-1"),
                    dbc.Input(
                        id="loop-interval",
                        type="number",
                        placeholder="60",
                        value=60,
                        min=1,
                        max=1440,  # Max 24 hours
                        className="mb-2"
                    ),
                ], width=6),
            ]),
            dbc.Row([
                dbc.Col([
                    dbc.Switch(
                        id="market-hour-enabled",
                        label="Trade at Market Hour",
                        value=False,
                        className="mb-2"
                    ),
                ], width=6),
                dbc.Col([
                    dbc.Label("Trading Hours (e.g., 10,15 for 10AM & 3PM)", className="mb-1"),
                    dbc.Input(
                        id="market-hours-input",
                        type="text",
                        placeholder="e.g., 11,13",
                        value="",
                        className="mb-2"
                    ),
                ], width=6),
            ]),
            # Market hours validation message
            html.Div(id="market-hours-validation", className="mb-2"),
            # Add scheduling mode information display
            html.Div(id="scheduling-mode-info", className="mb-3"),
            html.H5("Automated Trading:", className="mt-3"),
            dbc.Row([
                dbc.Col([
                    dbc.Switch(
                        id="trade-after-analyze",
                        label="Trade After Analyze",
                        value=False,
                        className="mb-2"
                    ),
                ], width=6),
                dbc.Col([
                    dbc.Label("Order Amount ($)", className="mb-1"),
                    dbc.Input(
                        id="trade-dollar-amount",
                        type="number",
                        placeholder="4500",
                        value=4500,
                        min=1,
                        max=10000000,
                        className="mb-2"
                    ),
                ], width=6),
            ]),
            # Add trading mode information display
            html.Div(id="trade-after-analyze-info", className="mb-3"),
            html.H5("LLM Quick Thinker Model:", className="mt-3"),
            _create_llm_model_dropdown("quick-llm", "quick_think"),
            html.H5("LLM Deep Thinker Model:", className="mt-3"),
            _create_llm_model_dropdown("deep-llm", "deep_think"),
            # Dynamic Start/Stop button
            html.Div(id="control-button-container", children=[
                dbc.Button(
                    "Start Analysis",
                    id="control-btn",
                    color="primary",
                    size="lg",
                    className="w-100 mt-2"
                )
            ]),
            html.Div(id="result-text", className="mt-3")
        ]),
        className="mb-4",
    ) 
