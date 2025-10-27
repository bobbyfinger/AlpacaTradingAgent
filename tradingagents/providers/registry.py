"""
Provider registry for managing LLM providers in the trading agents system.

This module provides a centralized registry for managing LLM providers,
enabling dynamic provider registration, discovery, and instantiation.
"""

from typing import Dict, Type, Optional, List, Any
import logging
from .base import LLMProvider, LLMProviderError

logger = logging.getLogger(__name__)


class ProviderRegistry:
    """
    Registry for managing LLM providers.
    
    This class provides a centralized way to register, discover, and instantiate
    LLM providers. It supports both built-in providers and dynamic registration
    of custom providers.
    """
    
    _providers: Dict[str, Type[LLMProvider]] = {}
    _instances: Dict[str, LLMProvider] = {}
    
    @classmethod
    def register_provider(cls, name: str, provider_class: Type[LLMProvider]) -> None:
        """
        Register a new LLM provider.
        
        Args:
            name: Provider name (must be unique)
            provider_class: Provider class that inherits from LLMProvider
            
        Raises:
            ValueError: If provider name is already registered
            TypeError: If provider_class doesn't inherit from LLMProvider
        """
        if name in cls._providers:
            raise ValueError(f"Provider '{name}' is already registered")
        
        if not issubclass(provider_class, LLMProvider):
            raise TypeError(f"Provider class must inherit from LLMProvider")
        
        cls._providers[name] = provider_class
        logger.info(f"Registered LLM provider: {name}")
    
    @classmethod
    def unregister_provider(cls, name: str) -> None:
        """
        Unregister an LLM provider.
        
        Args:
            name: Provider name to unregister
        """
        if name in cls._providers:
            del cls._providers[name]
            logger.info(f"Unregistered LLM provider: {name}")
        
        # Clear any cached instances
        if name in cls._instances:
            del cls._instances[name]
    
    @classmethod
    def get_provider_class(cls, name: str) -> Type[LLMProvider]:
        """
        Get the provider class by name.
        
        Args:
            name: Provider name
            
        Returns:
            Provider class
            
        Raises:
            ValueError: If provider is not registered
        """
        if name not in cls._providers:
            raise ValueError(f"Unknown provider: {name}. Available providers: {list(cls._providers.keys())}")
        
        return cls._providers[name]
    
    @classmethod
    def create_provider(cls, name: str, config: Dict[str, Any]) -> LLMProvider:
        """
        Create a new provider instance.
        
        Args:
            name: Provider name
            config: Provider configuration
            
        Returns:
            Provider instance
            
        Raises:
            ValueError: If provider is not registered
            LLMProviderError: If provider creation fails
        """
        provider_class = cls.get_provider_class(name)
        
        try:
            return provider_class(config)
        except Exception as e:
            raise LLMProviderError(f"Failed to create provider '{name}': {e}")
    
    @classmethod
    def get_provider_instance(cls, name: str, config: Optional[Dict[str, Any]] = None) -> LLMProvider:
        """
        Get a provider instance, creating one if necessary.
        
        This method provides singleton-like behavior for provider instances
        with the same configuration.
        
        Args:
            name: Provider name
            config: Provider configuration (required for first creation)
            
        Returns:
            Provider instance
            
        Raises:
            ValueError: If provider is not registered
            LLMProviderError: If provider creation fails
        """
        # Create a cache key based on provider name and config hash
        cache_key = name
        if config:
            import hashlib
            import json
            config_str = json.dumps(config, sort_keys=True)
            config_hash = hashlib.md5(config_str.encode()).hexdigest()[:8]
            cache_key = f"{name}_{config_hash}"
        
        # Return cached instance if available
        if cache_key in cls._instances:
            return cls._instances[cache_key]
        
        # Create new instance
        if config is None:
            raise ValueError(f"Configuration required for first creation of provider '{name}'")
        
        instance = cls.create_provider(name, config)
        cls._instances[cache_key] = instance
        return instance
    
    @classmethod
    def list_providers(cls) -> List[str]:
        """
        Get list of registered provider names.
        
        Returns:
            List of provider names
        """
        return list(cls._providers.keys())
    
    @classmethod
    def provider_exists(cls, name: str) -> bool:
        """
        Check if a provider is registered.
        
        Args:
            name: Provider name
            
        Returns:
            True if provider exists, False otherwise
        """
        return name in cls._providers
    
    @classmethod
    def clear_cache(cls) -> None:
        """Clear all cached provider instances."""
        cls._instances.clear()
        logger.info("Cleared all provider instance cache")
    
    @classmethod
    def get_provider_info(cls, name: str) -> Dict[str, Any]:
        """
        Get information about a provider.
        
        Args:
            name: Provider name
            
        Returns:
            Dictionary with provider information
            
        Raises:
            ValueError: If provider is not registered
        """
        provider_class = cls.get_provider_class(name)
        
        # Create a temporary instance to get models
        try:
            # Try with minimal config for testing
            temp_config = {"api_key": "test_key"}
            temp_instance = provider_class(temp_config)
            models = temp_instance.get_models()
            supports_streaming = temp_instance.supports_streaming()
            supports_embeddings = temp_instance.supports_embeddings()
        except Exception:
            # If we can't create an instance, provide default info
            models = {"quick_think": [], "deep_think": []}
            supports_streaming = False
            supports_embeddings = True
        
        return {
            "name": name,
            "class": provider_class.__name__,
            "module": provider_class.__module__,
            "models": models,
            "supports_streaming": supports_streaming,
            "supports_embeddings": supports_embeddings,
        }


# Register built-in providers
def _register_builtin_providers():
    """Register built-in providers."""
    from .openai_provider import OpenAIProvider
    from .chutes_provider import ChutesProvider
    
    ProviderRegistry.register_provider("openai", OpenAIProvider)
    ProviderRegistry.register_provider("chutes", ChutesProvider)


# Auto-register built-in providers when module is imported
_register_builtin_providers()