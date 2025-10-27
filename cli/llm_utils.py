"""
Enhanced CLI utilities for LLM provider selection and configuration.

This module provides enhanced CLI functions that support multiple LLM providers
through the provider abstraction layer, while maintaining backward compatibility
with existing CLI workflows.
"""

import questionary
from typing import List, Optional, Tuple, Dict, Any
from rich.console import Console
from cli.models import AnalystType
from tradingagents.dataflows.llm_config import get_llm_config
from tradingagents.providers.registry import ProviderRegistry

# Initialize console for rich output
console = Console()

ANALYST_ORDER = [
    ("Market Analyst", AnalystType.MARKET),
    ("Social Media Analyst", AnalystType.SOCIAL),
    ("News Analyst", AnalystType.NEWS),
    ("Fundamentals Analyst", AnalystType.FUNDAMENTALS),
]


def get_ticker() -> str:
    """Prompt the user to enter a ticker symbol."""
    ticker = questionary.text(
        "Enter the ticker symbol to analyze:",
        validate=lambda x: len(x.strip()) > 0 or "Please enter a valid ticker symbol.",
        style=questionary.Style(
            [
                ("text", "fg:green"),
                ("highlighted", "noinherit"),
            ]
        ),
    ).ask()

    if not ticker:
        console.print("\n[red]No ticker symbol provided. Exiting...[/red]")
        exit(1)

    return ticker.strip().upper()


def get_analysis_date() -> str:
    """Prompt the user to enter a date in YYYY-MM-DD format."""
    import re
    from datetime import datetime

    def validate_date(date_str: str) -> bool:
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_str):
            return False
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    date = questionary.text(
        "Enter the analysis date (YYYY-MM-DD):",
        validate=lambda x: validate_date(x.strip()) or "Please enter a valid date in YYYY-MM-DD format.",
        style=questionary.Style(
            [
                ("text", "fg:green"),
                ("highlighted", "noinherit"),
            ]
        ),
    ).ask()

    if not date:
        console.print("\n[red]No date provided. Exiting...[/red]")
        exit(1)

    return date.strip()


def get_available_providers_and_models() -> Dict[str, Dict[str, List[str]]]:
    """
    Get available providers and their models.
    
    Returns:
        Dictionary mapping provider names to their model lists
    """
    try:
        llm_config = get_llm_config()
        return llm_config.get_all_available_models()
    except Exception as e:
        console.print(f"[red]Error loading providers: {e}[/red]")
        return {"openai": {"quick_think": [], "deep_think": []}}


def get_provider_model_choices(model_type: str) -> List[questionary.Choice]:
    """
    Get model choices for all providers for a specific model type.
    
    Args:
        model_type: "quick_think" or "deep_think"
        
    Returns:
        List of questionary choices
    """
    models_data = get_available_providers_and_models()
    choices = []
    
    for provider_name, provider_models in models_data.items():
        models = provider_models.get(model_type, [])
        for model in models:
            display_name = f"{provider_name.upper()} - {model}"
            value = f"{provider_name}:{model}"
            choices.append(questionary.Choice(display_name, value=value))
    
    # If no models found, add fallback options
    if not choices:
        if model_type == "quick_think":
            choices = [
                questionary.Choice("OpenAI - gpt-4o-mini", "openai:gpt-4o-mini"),
                questionary.Choice("OpenAI - gpt-5-nano", "openai:gpt-5-nano"),
            ]
        else:
            choices = [
                questionary.Choice("OpenAI - o3-mini", "openai:o3-mini"),
                questionary.Choice("OpenAI - gpt-5", "openai:gpt-5"),
            ]
    
    return choices


def select_shallow_thinking_agent() -> str:
    """Select shallow thinking LLM engine using an interactive selection."""
    
    choices = get_provider_model_choices("quick_think")
    
    choice = questionary.select(
        "Select Your [Quick-Thinking LLM Engine]:",
        choices=choices,
        instruction="\n- Use arrow keys to navigate\n- Press Enter to select",
        style=questionary.Style(
            [
                ("selected", "fg:magenta noinherit"),
                ("highlighted", "fg:magenta noinherit"),
                ("pointer", "fg:magenta noinherit"),
            ]
        ),
    ).ask()

    if choice is None:
        console.print(
            "\n[red]No quick thinking LLM engine selected. Exiting...[/red]"
        )
        exit(1)

    return choice


def select_deep_thinking_agent() -> str:
    """Select deep thinking LLM engine using an interactive selection."""
    
    choices = get_provider_model_choices("deep_think")
    
    choice = questionary.select(
        "Select Your [Deep-Thinking LLM Engine]:",
        choices=choices,
        instruction="\n- Use arrow keys to navigate\n- Press Enter to select",
        style=questionary.Style(
            [
                ("selected", "fg:cyan noinherit"),
                ("highlighted", "fg:cyan noinherit"),
                ("pointer", "fg:cyan noinherit"),
            ]
        ),
    ).ask()

    if choice is None:
        console.print(
            "\n[red]No deep thinking LLM engine selected. Exiting...[/red]"
        )
        exit(1)

    return choice


def select_provider() -> str:
    """
    Select LLM provider using interactive selection.
    
    Returns:
        Selected provider name
    """
    try:
        providers = ProviderRegistry.list_providers()
        choices = [
            questionary.Choice(provider.upper(), provider)
            for provider in providers
        ]
    except Exception as e:
        console.print(f"[red]Error loading providers: {e}[/red]")
        choices = [
            questionary.Choice("OPENAI", "openai"),
            questionary.Choice("CHUTES", "chutes"),
        ]
    
    choice = questionary.select(
        "Select LLM Provider:",
        choices=choices,
        instruction="\n- Use arrow keys to navigate\n- Press Enter to select",
        style=questionary.Style(
            [
                ("selected", "fg:blue noinherit"),
                ("highlighted", "fg:blue noinherit"),
                ("pointer", "fg:blue noinherit"),
            ]
        ),
    ).ask()

    if choice is None:
        console.print("\n[red]No provider selected. Exiting...[/red]")
        exit(1)

    return choice


def select_model_for_provider(provider: str, model_type: str) -> str:
    """
    Select a model for a specific provider.
    
    Args:
        provider: Provider name
        model_type: "quick_think" or "deep_think"
        
    Returns:
        Selected model name
    """
    try:
        llm_config = get_llm_config()
        models = llm_config.get_available_models(provider)
        model_list = models.get(model_type, [])
        
        if not model_list:
            console.print(f"[red]No {model_type} models available for {provider}[/red]")
            return ""
        
        choices = [
            questionary.Choice(model, model)
            for model in model_list
        ]
        
        choice = questionary.select(
            f"Select {model_type.replace('_', ' ').title()} Model for {provider.upper()}:",
            choices=choices,
            instruction="\n- Use arrow keys to navigate\n- Press Enter to select",
        ).ask()
        
        return choice or ""
        
    except Exception as e:
        console.print(f"[red]Error loading models for {provider}: {e}[/red]")
        return ""


def configure_llm_settings() -> Dict[str, str]:
    """
    Interactive LLM configuration wizard.
    
    Returns:
        Dictionary with selected LLM settings
    """
    console.print("[bold blue]LLM Configuration Wizard[/bold blue]")
    console.print("This wizard will help you configure your LLM providers and models.\n")
    
    settings = {}
    
    # Step 1: Select quick thinking model
    console.print("[bold]Step 1: Quick Thinking Model[/bold]")
    quick_model = select_shallow_thinking_agent()
    settings["quick_think_llm"] = quick_model
    console.print(f"[green]✓[/green] Selected: {quick_model}\n")
    
    # Step 2: Select deep thinking model
    console.print("[bold]Step 2: Deep Thinking Model[/bold]")
    deep_model = select_deep_thinking_agent()
    settings["deep_think_llm"] = deep_model
    console.print(f"[green]✓[/green] Selected: {deep_model}\n")
    
    # Step 3: Show configuration summary
    console.print("[bold]Configuration Summary:[/bold]")
    console.print(f"Quick Think: {quick_model}")
    console.print(f"Deep Think: {deep_model}")
    
    # Step 4: Confirm
    confirm = questionary.confirm(
        "Save this configuration?",
        default=True,
        style=questionary.Style([
            ("selected", "fg:green"),
        ])
    ).ask()
    
    if confirm:
        console.print("[green]✓ Configuration saved![/green]")
    else:
        console.print("[yellow]Configuration not saved.[/yellow]")
    
    return settings


def test_provider_connection(provider: str) -> bool:
    """
    Test connection to a specific provider.
    
    Args:
        provider: Provider name to test
        
    Returns:
        True if connection is successful, False otherwise
    """
    try:
        llm_config = get_llm_config()
        
        if not llm_config.is_provider_configured(provider):
            console.print(f"[red]Provider {provider} is not configured[/red]")
            return False
        
        provider_instance = llm_config.get_provider_instance(provider)
        success = provider_instance.test_connection()
        
        if success:
            console.print(f"[green]✓ Connection to {provider} successful[/green]")
        else:
            console.print(f"[red]✗ Connection to {provider} failed[/red]")
        
        return success
        
    except Exception as e:
        console.print(f"[red]Error testing {provider} connection: {e}[/red]")
        return False


def show_provider_status() -> None:
    """Display status of all configured providers."""
    console.print("[bold blue]LLM Provider Status[/bold blue]\n")
    
    try:
        llm_config = get_llm_config()
        providers = llm_config.list_configured_providers()
        default_provider = llm_config.get_default_provider()
        
        for provider in providers:
            # Test connection
            status = "🔴 Disconnected"
            try:
                if test_provider_connection(provider):
                    status = "🟢 Connected"
            except:
                pass
            
            # Mark default provider
            default_marker = " (DEFAULT)" if provider == default_provider else ""
            
            console.print(f"{provider.upper()}{default_marker}: {status}")
        
        console.print(f"\nDefault Provider: {default_provider.upper()}")
        
    except Exception as e:
        console.print(f"[red]Error getting provider status: {e}[/red]")


def get_analyst_selection() -> List[AnalystType]:
    """
    Get analyst selection from user.
    
    Returns:
        List of selected analyst types
    """
    choices = [
        questionary.Choice("Market Analyst", value=AnalystType.MARKET, checked=True),
        questionary.Choice("Social Media Analyst", value=AnalystType.SOCIAL, checked=True),
        questionary.Choice("News Analyst", value=AnalystType.NEWS, checked=True),
        questionary.Choice("Fundamentals Analyst", value=AnalystType.FUNDAMENTALS, checked=True),
        questionary.Choice("Macro Analyst", value=AnalystType.MACRO, checked=True),
    ]
    
    selected = questionary.checkbox(
        "Select analysts to run:",
        choices=choices,
        instruction="\n- Use arrow keys to navigate\n- Use space to toggle selection\n- Press Enter to confirm",
        style=questionary.Style([
            ("selected", "fg:green"),
            ("highlighted", "fg:green"),
        ])
    ).ask()
    
    if not selected:
        console.print("\n[red]No analysts selected. Exiting...[/red]")
        exit(1)
    
    return selected


def validate_model_selection(model: str) -> bool:
    """
    Validate that a model selection is properly formatted.
    
    Args:
        model: Model string in format "provider:model"
        
    Returns:
        True if valid, False otherwise
    """
    if ":" not in model:
        return False
    
    provider, model_name = model.split(":", 1)
    
    try:
        if not ProviderRegistry.provider_exists(provider):
            return False
        
        # Check if model exists for provider
        llm_config = get_llm_config()
        models = llm_config.get_available_models(provider)
        all_models = models.get("quick_think", []) + models.get("deep_think", [])
        
        return model_name in all_models
        
    except Exception:
        return False


def get_model_info(model: str) -> Dict[str, Any]:
    """
    Get detailed information about a model.
    
    Args:
        model: Model string in format "provider:model"
        
    Returns:
        Dictionary with model information
    """
    if not validate_model_selection(model):
        return {}
    
    provider, model_name = model.split(":", 1)
    
    try:
        llm_config = get_llm_config()
        provider_instance = llm_config.get_provider_instance(provider)
        models = provider_instance.get_models()
        
        # Find the model in the provider's model list
        for model_list in models.values():
            for m in model_list:
                if m.name == model_name:
                    return {
                        "name": m.name,
                        "provider": m.provider,
                        "model_type": m.model_type,
                        "description": m.description,
                        "max_tokens": m.max_tokens,
                        "cost_per_1k_tokens": m.cost_per_1k_tokens,
                    }
        
        return {}
        
    except Exception as e:
        console.print(f"[red]Error getting model info: {e}[/red]")
        return {}


def show_model_comparison() -> None:
    """Display comparison table of available models."""
    console.print("[bold blue]Available Models Comparison[/bold blue]\n")
    
    try:
        models_data = get_available_providers_and_models()
        
        for provider, models in models_data.items():
            console.print(f"[bold]{provider.upper()} Models:[/bold]")
            
            for model_type, model_list in models.items():
                if model_list:
                    console.print(f"  {model_type.replace('_', ' ').title()}:")
                    for model in model_list[:3]:  # Show first 3 models
                        info = get_model_info(f"{provider}:{model}")
                        description = info.get("description", "No description")
                        console.print(f"    • {model} - {description}")
                    
                    if len(model_list) > 3:
                        console.print(f"    ... and {len(model_list) - 3} more models")
            
            console.print()
        
    except Exception as e:
        console.print(f"[red]Error showing model comparison: {e}[/red]")