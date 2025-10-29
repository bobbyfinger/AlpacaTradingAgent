import questionary
from typing import List, Optional, Tuple, Dict
from rich.console import Console
from cli.models import AnalystType

# Initialize console for output
console = Console()

# Provider integration functions
def get_available_models():
    """Get available models from all registered providers."""
    # Fallback models for backward compatibility
    fallback_models = {
        "quick_think": [
            ("gpt-5-nano", "OpenAI", "Ultra-efficient model for lightweight tasks"),
            ("gpt-5-mini", "OpenAI", "Streamlined model balancing speed and capability"),
            ("gpt-4.1", "OpenAI", "Proven flagship model for complex operations"),
            ("gpt-4.1-mini", "OpenAI", "Compact variant with strong performance"),
            ("gpt-4.1-nano", "OpenAI", "Minimalist model for basic automation"),
            ("gpt-4o", "OpenAI", "Versatile model for general-purpose reasoning"),
            ("gpt-4o-mini", "OpenAI", "Optimized for speed and efficiency in simple tasks"),
        ],
        "deep_think": [
            ("gpt-5", "OpenAI", "Next-gen flagship model for high-complexity tasks"),
            ("gpt-5-mini", "OpenAI", "Streamlined model balancing speed and capability"),
            ("gpt-5-nano", "OpenAI", "Ultra-efficient model for lightweight tasks"),
            ("gpt-4.1", "OpenAI", "Proven flagship model for complex operations"),
            ("gpt-4.1-mini", "OpenAI", "Compact variant with strong performance"),
            ("gpt-4.1-nano", "OpenAI", "Minimalist model for basic automation"),
            ("gpt-4o", "OpenAI", "Versatile model for general-purpose reasoning"),
            ("o4-mini", "OpenAI", "Lightweight reasoning model optimized for structure"),
            ("o3-mini", "OpenAI", "High-efficiency reasoning model"),
            ("o3", "OpenAI", "Full-capability advanced reasoning model"),
            ("o1", "OpenAI", "Top-tier expert model for problem-solving"),
        ]
    }
    
    # Try to get models from provider system
    try:
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from tradingagents.providers.registry import ProviderRegistry
        
        if ProviderRegistry.list_providers():
            models = {"quick_think": [], "deep_think": []}
            
            for provider_name in ProviderRegistry.list_providers():
                try:
                    provider_info = ProviderRegistry.get_provider_info(provider_name)
                    provider_models = provider_info.get("models", {})
                    
                    for model_type, model_list in provider_models.items():
                        if model_type in models:
                            for model in model_list:
                                display_name = f"{model.name} ({provider_name.title()})"
                                description = model.description or f"{model.name} from {provider_name.title()}"
                                models[model_type].append((model.name, provider_name.title(), description))
                
                except Exception:
                    # If provider fails, continue with others
                    continue
            
            # If we got models from providers, use them
            if models["quick_think"] or models["deep_think"]:
                return models
    
    except ImportError:
        pass
    
    # Return fallback models
    return fallback_models

def format_model_options(models_list):
    """Format model list for questionary choices."""
    choices = []
    for model_name, provider, description in models_list:
        display_text = f"{model_name} - {provider}: {description}"
        choices.append(questionary.Choice(display_text, value=model_name))
    return choices

def get_available_providers():
    """Get list of available providers."""
    try:
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from tradingagents.providers.registry import ProviderRegistry
        
        providers = ProviderRegistry.list_providers()
        if providers:
            return providers
    except ImportError:
        pass
    
    # Fallback providers
    return ["openai"]

def select_providers():
    """Select providers to use for model selection."""
    providers = get_available_providers()
    
    if len(providers) == 1:
        # If only one provider, return it
        return [providers[0]]
    
    choices = [
        questionary.Choice(f"{provider.title()}", value=provider)
        for provider in providers
    ]
    
    selected_providers = questionary.checkbox(
        "Select LLM Providers to Use:",
        choices=choices,
        instruction="\n- Press Space to select/unselect providers\n- Press 'a' to select/unselect all\n- Press Enter when done",
        validate=lambda x: len(x) > 0 or "You must select at least one provider.",
        style=questionary.Style([
            ("checkbox-selected", "fg:cyan"),
            ("selected", "fg:cyan noinherit"),
            ("highlighted", "noinherit"),
            ("pointer", "noinherit"),
        ]),
    ).ask()
    
    if not selected_providers:
        console.print("\n[red]No providers selected. Exiting...[/red]")
        exit(1)
    
    return selected_providers

def filter_models_by_provider(models, selected_providers):
    """Filter models by selected providers."""
    filtered_models = {"quick_think": [], "deep_think": []}
    
    for model_type, model_list in models.items():
        for model_name, provider, description in model_list:
            if provider.lower() in [p.lower() for p in selected_providers]:
                filtered_models[model_type].append((model_name, provider, description))
    
    return filtered_models

def validate_provider(provider_name):
    """Validate if a provider is available and functional."""
    try:
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from tradingagents.providers.registry import ProviderRegistry
        
        if not ProviderRegistry.provider_exists(provider_name):
            return False, f"Provider '{provider_name}' is not registered"
        
        # Try to get provider info to test if it's functional
        try:
            provider_info = ProviderRegistry.get_provider_info(provider_name)
            models = provider_info.get("models", {})
            if not models.get("quick_think") and not models.get("deep_think"):
                return False, f"Provider '{provider_name}' has no available models"
            return True, f"Provider '{provider_name}' is available"
        except Exception as e:
            return False, f"Provider '{provider_name}' is not accessible: {str(e)}"
            
    except ImportError:
        # Fallback validation for basic providers
        if provider_name.lower() == "openai":
            return True, "Provider 'openai' is available (fallback mode)"
        return False, f"Provider '{provider_name}' is not available in fallback mode"

def validate_providers(provider_list):
    """Validate a list of providers and return validation results."""
    results = []
    valid_providers = []
    
    for provider in provider_list:
        is_valid, message = validate_provider(provider)
        results.append((provider, is_valid, message))
        if is_valid:
            valid_providers.append(provider)
    
    return valid_providers, results

def test_provider_connection(provider_name, config=None):
    """Test connection to a specific provider."""
    try:
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from tradingagents.providers.registry import ProviderRegistry
        
        if not ProviderRegistry.provider_exists(provider_name):
            return False, f"Provider '{provider_name}' is not registered"
        
        # Try to create a provider instance with minimal config
        test_config = config or {"api_key": "test_key"}
        try:
            provider = ProviderRegistry.create_provider(provider_name, test_config)
            # Test connection by getting models
            models = provider.get_models()
            return True, f"Connected to {provider_name} successfully"
        except Exception as e:
            return False, f"Failed to connect to {provider_name}: {str(e)}"
            
    except ImportError:
        return False, "Provider system not available in fallback mode"

def handle_provider_error(provider_name, error_message):
    """Handle provider errors with user-friendly messages."""
    console.print(f"[red]Provider Error:[/red] {error_message}")
    
    # Provide helpful suggestions based on error type
    if "api_key" in error_message.lower():
        console.print("[yellow]Suggestion:[/yellow] Check your API key configuration")
    elif "connection" in error_message.lower():
        console.print("[yellow]Suggestion:[/yellow] Check your internet connection")
    elif "not registered" in error_message.lower():
        console.print("[yellow]Suggestion:[/yellow] Provider may not be properly installed")
    else:
        console.print("[yellow]Suggestion:[/yellow] Try selecting a different provider")
    
    console.print()

def safe_get_models_with_validation(selected_providers):
    """Get models with provider validation and error handling."""
    if not selected_providers:
        console.print("[red]No providers selected[/red]")
        return {"quick_think": [], "deep_think": []}
    
    # Validate providers
    valid_providers, validation_results = validate_providers(selected_providers)
    
    # Display validation results
    for provider, is_valid, message in validation_results:
        if is_valid:
            console.print(f"[green]✓[/green] {message}")
        else:
            console.print(f"[red]✗[/red] {message}")
            handle_provider_error(provider, message)
    
    if not valid_providers:
        console.print("[red]No valid providers available. Please check your configuration.[/red]")
        return {"quick_think": [], "deep_think": []}
    
    # Get models from valid providers
    try:
        models = get_available_models()
        filtered_models = filter_models_by_provider(models, valid_providers)
        
        # Check if we have models for both types
        if not filtered_models["quick_think"]:
            console.print("[yellow]Warning:[/yellow] No quick think models available from selected providers")
        if not filtered_models["deep_think"]:
            console.print("[yellow]Warning:[/yellow] No deep think models available from selected providers")
        
        return filtered_models
        
    except Exception as e:
        console.print(f"[red]Error getting models:[/red] {str(e)}")
        return {"quick_think": [], "deep_think": []}

# Provider switching and configuration management
import json
import os

CONFIG_FILE = os.path.expanduser("~/.tradingagents_cli_config.json")

def load_provider_config():
    """Load provider configuration from file."""
    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
    except Exception as e:
        console.print(f"[yellow]Warning:[/yellow] Could not load config: {e}")
    
    return {
        "selected_providers": ["openai"],
        "provider_configs": {},
        "default_models": {
            "quick_think": "gpt-5-nano",
            "deep_think": "gpt-5"
        }
    }

def save_provider_config(config):
    """Save provider configuration to file."""
    try:
        os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=2)
        return True
    except Exception as e:
        console.print(f"[red]Error saving config:[/red] {e}")
        return False

def switch_providers():
    """Interactive provider switching interface."""
    config = load_provider_config()
    current_providers = config.get("selected_providers", ["openai"])
    
    console.print(f"[bold]Current providers:[/bold] {', '.join(current_providers)}")
    console.print()
    
    # Get available providers
    available_providers = get_available_providers()
    
    if not available_providers:
        console.print("[red]No providers available[/red]")
        return False
    
    # Provider selection
    # Ensure current_providers is a list for consistency
    if not isinstance(current_providers, list):
        current_providers = [current_providers] if current_providers else []
    
    choices = [
        questionary.Choice(
            f"{provider.title()} {'✓' if provider in current_providers else ''}", 
            value=provider
        )
        for provider in available_providers
    ]
    
    # Don't use 'default' parameter - questionary has issues with it
    # Instead, pre-select choices based on current_providers
    new_providers = questionary.checkbox(
        "Select providers to use:",
        choices=choices,
        instruction="\n- Press Space to select/unselect providers\n- Press 'a' to select/unselect all\n- Press Enter when done",
        validate=lambda x: len(x) > 0 or "You must select at least one provider.",
        style=questionary.Style([
            ("checkbox-selected", "fg:cyan"),
            ("selected", "fg:cyan noinherit"),
            ("highlighted", "noinherit"),
            ("pointer", "noinherit"),
        ]),
    ).ask()
    
    if new_providers is None:
        return False
    
    if new_providers != current_providers:
        # Validate new providers
        valid_providers, validation_results = validate_providers(new_providers)
        
        if not valid_providers:
            console.print("[red]No valid providers selected. Keeping current configuration.[/red]")
            return False
        
        # Update configuration
        config["selected_providers"] = valid_providers
        
        if save_provider_config(config):
            console.print(f"[green]✓[/green] Providers updated to: {', '.join(valid_providers)}")
            return True
        else:
            console.print("[red]Failed to save configuration[/red]")
            return False
    else:
        console.print("[yellow]No changes made to provider selection[/yellow]")
        return True

def quick_switch_provider():
    """Quick switch to a single provider."""
    config = load_provider_config()
    current_providers = config.get("selected_providers", ["openai"])
    
    console.print(f"[bold]Current providers:[/bold] {', '.join(current_providers)}")
    console.print()
    
    # Get available providers
    available_providers = get_available_providers()
    
    if not available_providers:
        console.print("[red]No providers available[/red]")
        return False
    
    # Quick provider selection
    choices = [
        questionary.Choice(f"{provider.title()}", value=provider)
        for provider in available_providers
    ]
    
    selected_provider = questionary.select(
        "Select primary provider:",
        choices=choices,
        instruction="\n- Use arrow keys to navigate\n- Press Enter to select",
        style=questionary.Style([
            ("selected", "fg:cyan noinherit"),
            ("highlighted", "fg:cyan noinherit"),
            ("pointer", "fg:cyan noinherit"),
        ]),
    ).ask()
    
    if selected_provider is None:
        return False
    
    # Validate selected provider
    is_valid, message = validate_provider(selected_provider)
    
    if not is_valid:
        console.print(f"[red]Provider validation failed:[/red] {message}")
        return False
    
    # Update configuration
    config["selected_providers"] = [selected_provider]
    
    if save_provider_config(config):
        console.print(f"[green]✓[/green] Switched to provider: {selected_provider}")
        return True
    else:
        console.print("[red]Failed to save configuration[/red]")
        return False

def show_provider_status():
    """Show current provider status and configuration."""
    config = load_provider_config()
    current_providers = config.get("selected_providers", ["openai"])
    default_models = config.get("default_models", {})
    
    console.print("[bold]Provider Configuration Status[/bold]")
    console.print()
    
    # Show selected providers
    console.print(f"[cyan]Selected Providers:[/cyan] {', '.join(current_providers)}")
    console.print()
    
    # Show provider validation status
    console.print("[cyan]Provider Status:[/cyan]")
    for provider in current_providers:
        is_valid, message = validate_provider(provider)
        status = "[green]✓[/green]" if is_valid else "[red]✗[/red]"
        console.print(f"  {status} {provider.title()}: {message}")
    console.print()
    
    # Show default models
    console.print("[cyan]Default Models:[/cyan]")
    console.print(f"  Quick Think: {default_models.get('quick_think', 'Not set')}")
    console.print(f"  Deep Think: {default_models.get('deep_think', 'Not set')}")
    console.print()
    
    # Show available models
    models = get_available_models()
    console.print("[cyan]Available Models:[/cyan]")
    
    for provider in current_providers:
        provider_models = {"quick_think": [], "deep_think": []}
        for model_type, model_list in models.items():
            for model_name, model_provider, description in model_list:
                if model_provider.lower() == provider.lower():
                    provider_models[model_type].append(model_name)
        
        console.print(f"  [bold]{provider.title()}:[/bold]")
        console.print(f"    Quick Think: {', '.join(provider_models['quick_think']) if provider_models['quick_think'] else 'None'}")
        console.print(f"    Deep Think: {', '.join(provider_models['deep_think']) if provider_models['deep_think'] else 'None'}")
        console.print()

def set_default_models():
    """Set default models for quick and deep thinking."""
    config = load_provider_config()
    current_providers = config.get("selected_providers", ["openai"])
    
    # Ensure default_models dict exists
    if "default_models" not in config:
        config["default_models"] = {}
    
    console.print("[bold]Set Default Models[/bold]")
    console.print()
    
    # Get available models
    models_data = safe_get_models_with_validation(current_providers)
    
    # Quick think model selection
    if models_data["quick_think"]:
        quick_choices = format_model_options(models_data["quick_think"])
        quick_model = questionary.select(
            "Select default quick think model:",
            choices=quick_choices,
            instruction="\n- Use arrow keys to navigate\n- Press Enter to select",
            style=questionary.Style([
                ("selected", "fg:yellow noinherit"),
                ("highlighted", "fg:yellow noinherit"),
                ("pointer", "fg:yellow noinherit"),
            ]),
        ).ask()
        
        if quick_model:
            config["default_models"]["quick_think"] = quick_model
            console.print(f"[green]✓[/green] Quick think model set to: {quick_model}")
    else:
        console.print("[yellow]No quick think models available[/yellow]")
    
    console.print()
    
    # Deep think model selection
    if models_data["deep_think"]:
        deep_choices = format_model_options(models_data["deep_think"])
        deep_model = questionary.select(
            "Select default deep think model:",
            choices=deep_choices,
            instruction="\n- Use arrow keys to navigate\n- Press Enter to select",
            style=questionary.Style([
                ("selected", "fg:yellow noinherit"),
                ("highlighted", "fg:yellow noinherit"),
                ("pointer", "fg:yellow noinherit"),
            ]),
        ).ask()
        
        if deep_model:
            config["default_models"]["deep_think"] = deep_model
            console.print(f"[green]✓[/green] Deep think model set to: {deep_model}")
    else:
        console.print("[yellow]No deep think models available[/yellow]")
    
    # Save configuration
    if save_provider_config(config):
        console.print("[green]✓[/green] Default models saved successfully")
    else:
        console.print("[red]Failed to save configuration[/red]")

# Help and documentation functions
def show_provider_help():
    """Show comprehensive help for providers."""
    console.print("[bold green]TradingAgents Provider Help[/bold green]\n")
    
    console.print("[bold]Overview[/bold]")
    console.print("TradingAgents supports multiple LLM providers through a unified interface.")
    console.print("Each provider offers different models with varying capabilities and costs.\n")
    
    console.print("[bold]Available Providers[/bold]")
    providers = get_available_providers()
    
    for provider in providers:
        is_valid, message = validate_provider(provider)
        status = "[green]✓ Available[/green]" if is_valid else "[red]✗ Unavailable[/red]"
        console.print(f"  {status} [cyan]{provider.title()}[/cyan]")
        
        # Show provider-specific info
        if provider.lower() == "openai":
            console.print("    Description: OpenAI's GPT models with strong reasoning capabilities")
            console.print("    Models: GPT-4 series, GPT-5 series, O1/O3 series")
            console.print("    Best for: General reasoning, complex analysis, structured tasks")
        elif provider.lower() == "chutes":
            console.print("    Description: Chutes.ai models optimized for speed and efficiency")
            console.print("    Models: Fast, Quick, Turbo, Pro, Ultra, Max series")
            console.print("    Best for: Quick responses, real-time analysis, high-throughput tasks")
        console.print()
    
    console.print("[bold]Provider Management Commands[/bold]")
    console.print("  [cyan]python cli/main.py providers[/cyan] - Interactive provider management")
    console.print("  [cyan]python cli/main.py provider-status[/cyan] - Show current provider status")
    console.print("  [cyan]python cli/main.py switch-provider[/cyan] - Switch providers")
    console.print("  [cyan]python cli/main.py quick-switch[/cyan] - Quick switch to single provider")
    console.print("  [cyan]python cli/main.py set-defaults[/cyan] - Set default models")
    console.print()
    
    console.print("[bold]Configuration File[/bold]")
    console.print(f"  Location: {CONFIG_FILE}")
    console.print("  The configuration file stores your provider preferences and default models.")
    console.print("  It's automatically created when you first configure providers.")
    console.print()
    
    console.print("[bold]Model Selection[/bold]")
    console.print("  Models are categorized into two types:")
    console.print("    [yellow]Quick Think[/yellow] - Fast models for simple tasks and initial analysis")
    console.print("    [yellow]Deep Think[/yellow] - Powerful models for complex reasoning and final decisions")
    console.print("  You can select different models for each type based on your needs.")
    console.print()
    
    console.print("[bold]Troubleshooting[/bold]")
    console.print("  [red]Provider not available:[/red] Check if the provider is properly installed")
    console.print("  [red]Connection failed:[/red] Verify your API keys and internet connection")
    console.print("  [red]No models available:[/red] Provider may be misconfigured or unavailable")
    console.print("  [red]Configuration errors:[/red] Delete the config file to reset to defaults")
    console.print()
    
    console.print("[bold]For more information[/bold]")
    console.print("  Check the project documentation or visit the provider websites.")

def show_model_comparison():
    """Show comparison of available models across providers."""
    console.print("[bold green]Model Comparison Guide[/bold green]\n")
    
    models = get_available_models()
    
    console.print("[bold]Quick Think Models (Fast & Efficient)[/bold]")
    console.print("These models are optimized for speed and are ideal for:")
    console.print("  • Initial data analysis and summarization")
    console.print("  • Quick decision making")
    console.print("  • High-throughput tasks")
    console.print()
    
    # Create comparison table for quick think models
    quick_table = Table(show_header=True, header_style="bold cyan", box=box.SIMPLE)
    quick_table.add_column("Model", style="green", width=20)
    quick_table.add_column("Provider", style="blue", width=15)
    quick_table.add_column("Best For", style="yellow", width=40)
    
    quick_recommendations = [
        ("gpt-5-nano", "OpenAI", "Ultra-fast initial analysis"),
        ("chutes-fast", "Chutes", "Real-time processing"),
        ("gpt-4o-mini", "OpenAI", "Balanced speed/quality"),
        ("chutes-quick", "Chutes", "Quick responses"),
    ]
    
    for model, provider, use_case in quick_recommendations:
        # Check if model is available
        available = any(m[0] == model for m in models.get("quick_think", []))
        status = "✓" if available else "✗"
        quick_table.add_row(f"{model} {status}", provider, use_case)
    
    console.print(quick_table)
    console.print()
    
    console.print("[bold]Deep Think Models (Powerful & Accurate)[/bold]")
    console.print("These models are optimized for accuracy and are ideal for:")
    console.print("  • Complex reasoning and analysis")
    console.print("  • Final decision making")
    console.print("  • Detailed report generation")
    console.print()
    
    # Create comparison table for deep think models
    deep_table = Table(show_header=True, header_style="bold cyan", box=box.SIMPLE)
    deep_table.add_column("Model", style="green", width=20)
    deep_table.add_column("Provider", style="blue", width=15)
    deep_table.add_column("Best For", style="yellow", width=40)
    
    deep_recommendations = [
        ("gpt-5", "OpenAI", "Maximum capability analysis"),
        ("chutes-max", "Chutes", "Advanced deep reasoning"),
        ("o1", "OpenAI", "Expert-level problem solving"),
        ("chutes-ultra", "Chutes", "Complex analysis"),
    ]
    
    for model, provider, use_case in deep_recommendations:
        # Check if model is available
        available = any(m[0] == model for m in models.get("deep_think", []))
        status = "✓" if available else "✗"
        deep_table.add_row(f"{model} {status}", provider, use_case)
    
    console.print(deep_table)
    console.print()
    
    console.print("[bold]Selection Tips[/bold]")
    console.print("  • [yellow]Start with Quick Think models[/yellow] for initial analysis")
    console.print("  • [yellow]Use Deep Think models[/yellow] for final decisions")
    console.print("  • [yellow]Consider cost vs speed[/yellow] based on your needs")
    console.print("  • [yellow]Test different combinations[/yellow] to find optimal setup")

def show_provider_examples():
    """Show practical examples of provider usage."""
    console.print("[bold green]Provider Usage Examples[/bold green]\n")
    
    console.print("[bold]Example 1: Balanced Setup[/bold]")
    console.print("  Providers: OpenAI")
    console.print("  Quick Think: gpt-4o-mini (fast, cost-effective)")
    console.print("  Deep Think: gpt-5 (powerful, accurate)")
    console.print("  Use case: General trading analysis with good balance")
    console.print()
    
    console.print("[bold]Example 2: Speed-Focused Setup[/bold]")
    console.print("  Providers: Chutes")
    console.print("  Quick Think: chutes-fast (ultra-fast)")
    console.print("  Deep Think: chutes-ultra (fast deep reasoning)")
    console.print("  Use case: High-frequency trading analysis")
    console.print()
    
    console.print("[bold]Example 3: Hybrid Setup[/bold]")
    console.print("  Providers: OpenAI, Chutes")
    console.print("  Quick Think: chutes-turbo (fast initial analysis)")
    console.print("  Deep Think: gpt-5 (powerful final decisions)")
    console.print("  Use case: Optimized for both speed and accuracy")
    console.print()
    
    console.print("[bold]Example 4: Cost-Optimized Setup[/bold]")
    console.print("  Providers: OpenAI")
    console.print("  Quick Think: gpt-5-nano (minimal cost)")
    console.print("  Deep Think: gpt-4.1-mini (balanced cost)")
    console.print("  Use case: Budget-conscious analysis")
    console.print()
    
    console.print("[bold]Configuration Commands for These Examples[/bold]")
    console.print("  [cyan]python cli/main.py providers[/cyan] - Then select providers")
    console.print("  [cyan]python cli/main.py set-defaults[/cyan] - Then set models")
    console.print("  [cyan]python cli/main.py analyze[/cyan] - Run analysis with your setup")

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
        validate=lambda x: validate_date(x.strip())
        or "Please enter a valid date in YYYY-MM-DD format.",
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


def select_analysts() -> List[AnalystType]:
    """Select analysts using an interactive checkbox."""
    choices = questionary.checkbox(
        "Select Your [Analysts Team]:",
        choices=[
            questionary.Choice(display, value=value) for display, value in ANALYST_ORDER
        ],
        instruction="\n- Press Space to select/unselect analysts\n- Press 'a' to select/unselect all\n- Press Enter when done",
        validate=lambda x: len(x) > 0 or "You must select at least one analyst.",
        style=questionary.Style(
            [
                ("checkbox-selected", "fg:green"),
                ("selected", "fg:green noinherit"),
                ("highlighted", "noinherit"),
                ("pointer", "noinherit"),
            ]
        ),
    ).ask()

    if not choices:
        console.print("\n[red]No analysts selected. Exiting...[/red]")
        exit(1)

    return choices


def select_research_depth() -> int:
    """Select research depth using an interactive selection."""

    # Define research depth options with their corresponding values
    DEPTH_OPTIONS = [
        ("Shallow - Quick research, few debate and strategy discussion rounds", 1),
        ("Medium - Middle ground, moderate debate rounds and strategy discussion", 3),
        ("Deep - Comprehensive research, in depth debate and strategy discussion", 5),
    ]

    choice = questionary.select(
        "Select Your [Research Depth]:",
        choices=[
            questionary.Choice(display, value=value) for display, value in DEPTH_OPTIONS
        ],
        instruction="\n- Use arrow keys to navigate\n- Press Enter to select",
        style=questionary.Style(
            [
                ("selected", "fg:yellow noinherit"),
                ("highlighted", "fg:yellow noinherit"),
                ("pointer", "fg:yellow noinherit"),
            ]
        ),
    ).ask()

    if choice is None:
        console.print("\n[red]No research depth selected. Exiting...[/red]")
        exit(1)

    return choice


def select_shallow_thinking_agent(selected_providers=None) -> str:
    """Select shallow thinking llm engine using an interactive selection."""
    
    # Get models with validation
    if selected_providers:
        models_data = safe_get_models_with_validation(selected_providers)
        shallow_models = models_data.get("quick_think", [])
    else:
        # Get all models without validation
        models = get_available_models()
        shallow_models = models.get("quick_think", [])
    
    if not shallow_models:
        # Fallback to hardcoded options if no models available
        console.print("[yellow]Using fallback models due to provider issues[/yellow]")
        shallow_models = [
            ("gpt-5-nano", "OpenAI", "Ultra-efficient model for lightweight tasks"),
            ("gpt-5-mini", "OpenAI", "Streamlined model balancing speed and capability"),
            ("gpt-4.1", "OpenAI", "Proven flagship model for complex operations"),
            ("gpt-4.1-mini", "OpenAI", "Compact variant with strong performance"),
            ("gpt-4.1-nano", "OpenAI", "Minimalist model for basic automation"),
            ("gpt-4o", "OpenAI", "Versatile model for general-purpose reasoning"),
            ("gpt-4o-mini", "OpenAI", "Optimized for speed and efficiency in simple tasks"),
        ]
    
    # Format choices for questionary
    choices = format_model_options(shallow_models)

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
            "\n[red]No shallow thinking llm engine selected. Exiting...[/red]"
        )
        exit(1)

    return choice


def select_deep_thinking_agent(selected_providers=None) -> str:
    """Select deep thinking llm engine using an interactive selection."""
    
    # Get models with validation
    if selected_providers:
        models_data = safe_get_models_with_validation(selected_providers)
        deep_models = models_data.get("deep_think", [])
    else:
        # Get all models without validation
        models = get_available_models()
        deep_models = models.get("deep_think", [])
    
    if not deep_models:
        # Fallback to hardcoded options if no models available
        console.print("[yellow]Using fallback models due to provider issues[/yellow]")
        deep_models = [
            ("gpt-5", "OpenAI", "Next-gen flagship model for high-complexity tasks"),
            ("gpt-5-mini", "OpenAI", "Streamlined model balancing speed and capability"),
            ("gpt-5-nano", "OpenAI", "Ultra-efficient model for lightweight tasks"),
            ("gpt-4.1", "OpenAI", "Proven flagship model for complex operations"),
            ("gpt-4.1-mini", "OpenAI", "Compact variant with strong performance"),
            ("gpt-4.1-nano", "OpenAI", "Minimalist model for basic automation"),
            ("gpt-4o", "OpenAI", "Versatile model for general-purpose reasoning"),
            ("o4-mini", "OpenAI", "Lightweight reasoning model optimized for structure"),
            ("o3-mini", "OpenAI", "High-efficiency reasoning model"),
            ("o3", "OpenAI", "Full-capability advanced reasoning model"),
            ("o1", "OpenAI", "Top-tier expert model for problem-solving"),
        ]
    
    # Format choices for questionary
    choices = format_model_options(deep_models)

    choice = questionary.select(
        "Select Your [Deep-Thinking LLM Engine]:",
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
        console.print("\n[red]No deep thinking llm engine selected. Exiting...[/red]")
        exit(1)

    return choice
