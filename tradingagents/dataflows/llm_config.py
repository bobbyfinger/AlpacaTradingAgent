"""
Enhanced LLM configuration system for the trading agents.

This module provides comprehensive configuration management for LLM providers,
supporting multiple providers, environment variables, and YAML configuration files.
"""

import os
import yaml
from typing import Dict, Any, Optional, List, Union
from pathlib import Path
from dotenv import load_dotenv
from tradingagents.providers.registry import ProviderRegistry
from tradingagents.providers.base import LLMProvider, LLMProviderError

# Load environment variables
load_dotenv()


class LLMConfig:
    """
    Enhanced configuration manager for LLM providers.
    
    This class manages configuration for multiple LLM providers, supporting
    environment variables, YAML files, and runtime configuration updates.
    """
    
    def __init__(self, config_file: Optional[str] = None, custom_models_file: Optional[str] = None):
        """
        Initialize LLM configuration.
        
        Args:
            config_file: Optional path to YAML configuration file
            custom_models_file: Optional path to custom models YAML file
        """
        self.config_file = config_file
        self.custom_models_file = custom_models_file
        self._config: Dict[str, Any] = {}
        self._custom_models: Dict[str, Any] = {}
        self._load_configuration()
    
    def _load_configuration(self) -> None:
        """Load configuration from environment and file."""
        # Start with default configuration
        self._config = self._get_default_config()
        
        # Load custom models first
        if self.custom_models_file and os.path.exists(self.custom_models_file):
            self._load_custom_models(self.custom_models_file)
        
        # Load from YAML file if provided
        if self.config_file and os.path.exists(self.config_file):
            self._load_from_file(self.config_file)
        
        # Override with environment variables
        self._load_from_environment()
        
        # Merge custom models into main config
        self._merge_custom_models()
        
        # Validate configuration
        self._validate_configuration()
    
    def _load_custom_models(self, custom_models_file: str) -> None:
        """
        Load custom models configuration from YAML file.
        
        Args:
            custom_models_file: Path to custom models YAML file
        """
        try:
            with open(custom_models_file, 'r') as f:
                self._custom_models = yaml.safe_load(f) or {}
        except Exception as e:
            raise LLMProviderError(f"Failed to load custom models from {custom_models_file}: {e}")
    
    def _merge_custom_models(self) -> None:
        """Merge custom models into main configuration."""
        if not self._custom_models:
            return
        
        # Update provider configurations with custom models
        if "providers" in self._custom_models:
            for provider_name, provider_config in self._custom_models["providers"].items():
                if provider_name not in self._config["providers"]:
                    self._config["providers"][provider_name] = {}
                
                # Merge provider config
                for key, value in provider_config.items():
                    if key == "models":
                        # Special handling for models
                        if "models" not in self._config["providers"][provider_name]:
                            self._config["providers"][provider_name]["models"] = {}
                        
                        for model_type, model_list in value.items():
                            self._config["providers"][provider_name]["models"][model_type] = model_list
                    else:
                        self._config["providers"][provider_name][key] = value
        
        # Update default models if specified
        if "default_configuration" in self._custom_models:
            default_config = self._custom_models["default_configuration"]
            
            # Only merge if default_config is not None/empty
            if default_config and isinstance(default_config, dict):
                if "quick_think_provider" in default_config:
                    quick_model = default_config.get("quick_think_model")
                    if quick_model:
                        self._config["default_models"]["quick_think"] = f"{default_config['quick_think_provider']}:{quick_model}"
                
                if "deep_think_provider" in default_config:
                    deep_model = default_config.get("deep_think_model")
                    if deep_model:
                        self._config["default_models"]["deep_think"] = f"{default_config['deep_think_provider']}:{deep_model}"
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration."""
        return {
            "default_provider": "openai",
            "default_models": {
                "quick_think": "openai:gpt-4o-mini",
                "deep_think": "openai:o3-mini"
            },
            "providers": {
                "openai": {
                    "api_key": None,
                    "base_url": None,
                },
                "chutes": {
                    "api_key": None,
                    "base_url": "https://api.chutes.ai",
                }
            },
            "fallback_providers": ["openai"],
            "retry_attempts": 3,
            "timeout": 60,
        }
    
    def _load_from_file(self, config_file: str) -> None:
        """
        Load configuration from YAML file.
        
        Args:
            config_file: Path to YAML configuration file
        """
        try:
            with open(config_file, 'r') as f:
                file_config = yaml.safe_load(f)
            
            if file_config:
                self._merge_config(self._config, file_config)
                
        except Exception as e:
            raise LLMProviderError(f"Failed to load configuration from {config_file}: {e}")
    
    def _load_from_environment(self) -> None:
        """Load configuration from environment variables."""
        # Provider selection
        if os.getenv("LLM_PROVIDER"):
            self._config["default_provider"] = os.getenv("LLM_PROVIDER")
        
        # Model overrides
        if os.getenv("QUICK_THINK_MODEL"):
            self._config["default_models"]["quick_think"] = os.getenv("QUICK_THINK_MODEL")
        
        if os.getenv("DEEP_THINK_MODEL"):
            self._config["default_models"]["deep_think"] = os.getenv("DEEP_THINK_MODEL")
        
        # OpenAI configuration
        if os.getenv("OPENAI_API_KEY"):
            self._config["providers"]["openai"]["api_key"] = os.getenv("OPENAI_API_KEY")
        
        if os.getenv("OPENAI_BASE_URL"):
            self._config["providers"]["openai"]["base_url"] = os.getenv("OPENAI_BASE_URL")
        
        # Chutes.ai configuration
        if os.getenv("CHUTES_API_KEY"):
            self._config["providers"]["chutes"]["api_key"] = os.getenv("CHUTES_API_KEY")
        
        if os.getenv("CHUTES_BASE_URL"):
            self._config["providers"]["chutes"]["base_url"] = os.getenv("CHUTES_BASE_URL")
        
        # Retry and timeout settings
        if os.getenv("LLM_RETRY_ATTEMPTS"):
            retry_attempts = os.getenv("LLM_RETRY_ATTEMPTS")
            if retry_attempts:
                self._config["retry_attempts"] = int(retry_attempts)
        
        if os.getenv("LLM_TIMEOUT"):
            timeout = os.getenv("LLM_TIMEOUT")
            if timeout:
                self._config["timeout"] = int(timeout)
    
    def _merge_config(self, base: Dict[str, Any], override: Dict[str, Any]) -> None:
        """
        Recursively merge configuration dictionaries.
        
        Args:
            base: Base configuration to merge into
            override: Override configuration
        """
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_config(base[key], value)
            else:
                base[key] = value
    
    def _validate_configuration(self) -> None:
        """Validate the loaded configuration."""
        # Check if default provider exists
        default_provider = self._config["default_provider"]
        if default_provider not in self._config["providers"]:
            raise LLMProviderError(f"Default provider '{default_provider}' not configured")
        
        # Check if default provider is registered
        if not ProviderRegistry.provider_exists(default_provider):
            raise LLMProviderError(f"Default provider '{default_provider}' is not registered")
        
        # Validate provider configurations
        for provider_name, provider_config in self._config["providers"].items():
            # Skip validation if provider_config is not a dict (it might be just a name string from YAML)
            if not isinstance(provider_config, dict):
                continue
            
            # Check for API key if the provider_config has an 'api_key' field
            if "api_key" in provider_config and not provider_config.get("api_key"):
                # Only require API key for the default provider
                if provider_name == default_provider:
                    raise LLMProviderError(f"API key required for default provider '{provider_name}'")
    
    def get_provider_config(self, provider_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Get configuration for a specific provider.
        
        Args:
            provider_name: Provider name (uses default if not specified)
            
        Returns:
            Provider configuration dictionary
        """
        provider_name = provider_name or self._config["default_provider"]
        
        if provider_name not in self._config["providers"]:
            raise LLMProviderError(f"Provider '{provider_name}' not configured")
        
        return self._config["providers"][provider_name].copy()
    
    def get_provider_instance(self, provider_name: Optional[str] = None) -> LLMProvider:
        """
        Get a provider instance.
        
        Args:
            provider_name: Provider name (uses default if not specified)
            
        Returns:
            LLMProvider instance
        """
        provider_name = provider_name or self._config["default_provider"]
        config = self.get_provider_config(provider_name)
        
        return ProviderRegistry.get_provider_instance(provider_name, config)
    
    def get_default_provider(self) -> str:
        """Get the default provider name."""
        return self._config["default_provider"]
    
    def set_default_provider(self, provider_name: str) -> None:
        """
        Set the default provider.
        
        Args:
            provider_name: New default provider name
        """
        if not ProviderRegistry.provider_exists(provider_name):
            raise LLMProviderError(f"Provider '{provider_name}' is not registered")
        
        if provider_name not in self._config["providers"]:
            raise LLMProviderError(f"Provider '{provider_name}' is not configured")
        
        self._config["default_provider"] = provider_name
    
    def get_default_model(self, model_type: str) -> str:
        """
        Get the default model for a type.
        
        Args:
            model_type: "quick_think" or "deep_think"
            
        Returns:
            Default model string in format "provider:model"
        """
        if model_type not in self._config["default_models"]:
            raise LLMProviderError(f"Unknown model type: {model_type}")
        
        return self._config["default_models"][model_type]
    
    def set_default_model(self, model_type: str, model: str) -> None:
        """
        Set the default model for a type.
        
        Args:
            model_type: "quick_think" or "deep_think"
            model: Model string in format "provider:model"
        """
        if model_type not in self._config["default_models"]:
            raise LLMProviderError(f"Unknown model type: {model_type}")
        
        # Validate model format
        if ":" not in model:
            raise LLMProviderError(f"Model must be in format 'provider:model', got: {model}")
        
        provider, model_name = model.split(":", 1)
        
        if not ProviderRegistry.provider_exists(provider):
            raise LLMProviderError(f"Provider '{provider}' is not registered")
        
        self._config["default_models"][model_type] = model
    
    def get_available_models(self, provider_name: Optional[str] = None) -> Dict[str, List[str]]:
        """
        Get available models from a provider.
        
        Args:
            provider_name: Provider name (uses default if not specified)
            
        Returns:
            Dictionary with quick_think and deep_think model lists
        """
        provider = self.get_provider_instance(provider_name)
        models = provider.get_models()
        
        # Convert to simple string lists
        return {
            "quick_think": [model.name for model in models.get("quick_think", [])],
            "deep_think": [model.name for model in models.get("deep_think", [])]
        }
    
    def get_all_available_models(self) -> Dict[str, Dict[str, List[str]]]:
        """
        Get available models from all configured providers.
        
        Returns:
            Dictionary mapping provider names to their model lists
        """
        all_models = {}
        
        for provider_name in self._config["providers"].keys():
            try:
                all_models[provider_name] = self.get_available_models(provider_name)
            except Exception as e:
                # Skip providers that can't be initialized
                print(f"Warning: Could not load models from {provider_name}: {e}")
                all_models[provider_name] = {"quick_think": [], "deep_think": []}
        
        return all_models
    
    def list_configured_providers(self) -> List[str]:
        """Get list of configured provider names."""
        return list(self._config["providers"].keys())
    
    def is_provider_configured(self, provider_name: str) -> bool:
        """
        Check if a provider is configured.
        
        Args:
            provider_name: Provider name to check
            
        Returns:
            True if provider is configured, False otherwise
        """
        return provider_name in self._config["providers"]
    
    def add_provider_config(self, provider_name: str, config: Dict[str, Any]) -> None:
        """
        Add configuration for a provider.
        
        Args:
            provider_name: Provider name
            config: Provider configuration
        """
        if not ProviderRegistry.provider_exists(provider_name):
            raise LLMProviderError(f"Provider '{provider_name}' is not registered")
        
        self._config["providers"][provider_name] = config.copy()
    
    def remove_provider_config(self, provider_name: str) -> None:
        """
        Remove configuration for a provider.
        
        Args:
            provider_name: Provider name to remove
        """
        if provider_name in self._config["providers"]:
            del self._config["providers"][provider_name]
        
        # Reset default provider if it was the removed one
        if self._config["default_provider"] == provider_name:
            remaining_providers = list(self._config["providers"].keys())
            if remaining_providers:
                self._config["default_provider"] = remaining_providers[0]
            else:
                raise LLMProviderError("Cannot remove last configured provider")
    
    def save_configuration(self, file_path: Optional[str] = None) -> None:
        """
        Save current configuration to YAML file.
        
        Args:
            file_path: Path to save configuration (uses original file if not specified)
        """
        save_path = file_path or self.config_file
        if not save_path:
            raise LLMProviderError("No file path specified for saving configuration")
        
        try:
            with open(save_path, 'w') as f:
                yaml.dump(self._config, f, default_flow_style=False, indent=2)
        except Exception as e:
            raise LLMProviderError(f"Failed to save configuration to {save_path}: {e}")
    
    def get_config_summary(self) -> Dict[str, Any]:
        """
        Get a summary of current configuration (excluding sensitive data).
        
        Returns:
            Configuration summary with API keys masked
        """
        summary = self._config.copy()
        
        # Mask API keys
        for provider_name, provider_config in summary["providers"].items():
            if provider_config.get("api_key"):
                provider_config["api_key"] = "***MASKED***"
        
        return summary


# Global configuration instance
_llm_config: Optional[LLMConfig] = None


def get_llm_config() -> LLMConfig:
    """
    Get the global LLM configuration instance.
    
    Returns:
        LLMConfig instance
    """
    global _llm_config
    if _llm_config is None:
        # Look for config file in common locations
        config_paths = [
            "config/llm_providers.yaml",
            "llm_providers.yaml",
            os.path.expanduser("~/.alpaca_trading_agent/llm_providers.yaml")
        ]
        
        config_file = None
        for path in config_paths:
            if os.path.exists(path):
                config_file = path
                break
        
        # Look for custom models file
        custom_models_paths = [
            "config/custom_models.yaml",
            "custom_models.yaml",
            os.path.expanduser("~/.alpaca_trading_agent/custom_models.yaml")
        ]
        
        custom_models_file = None
        for path in custom_models_paths:
            if os.path.exists(path):
                custom_models_file = path
                break
        
        _llm_config = LLMConfig(config_file, custom_models_file)
    
    return _llm_config


def reset_llm_config() -> None:
    """Reset the global LLM configuration instance."""
    global _llm_config
    _llm_config = None