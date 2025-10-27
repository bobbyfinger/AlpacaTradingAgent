"""
Provider manager for coordinating multiple LLM providers.

This module manages multiple LLM providers and provides intelligent
routing, fallback, and load balancing capabilities.
"""

import os
import logging
from typing import Dict, List, Optional, Tuple, Any

from .base import LLMProvider, LLMResponse, LLMProviderError
from .chutes_provider import ChutesAIProvider
from .openai_provider import OpenAIProvider

logger = logging.getLogger(__name__)


class _ToolLLMWrapper:
    """
    Wrapper class to adapt LLM providers for tool function usage.
    
    Tool functions expect to call llm.invoke(messages) with just messages,
    but providers expect invoke(messages, model, **kwargs).
    """
    
    def __init__(self, provider: LLMProvider, model: str):
        self.provider = provider
        self.model = model
    
    def invoke(self, messages: List[Dict[str, str]], **kwargs):
        """
        Invoke the LLM with messages (tool function interface).
        
        Args:
            messages: List of message dictionaries
            **kwargs: Additional parameters
            
        Returns:
            LLMResponse object
        """
        return self.provider.invoke(messages, self.model, **kwargs)
    
    @property
    def content(self):
        """For compatibility with some tool function expectations."""
        return None


class ProviderManager:
    """Manages multiple LLM providers with intelligent routing and fallback."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize provider manager with configuration.

        Args:
            config: Configuration dictionary containing provider settings
        """
        self.config = config or {}
        self.providers: Dict[str, LLMProvider] = {}
        
        self._initialize_providers()
    
    def _initialize_providers(self) -> None:
        """Initialize providers based on configuration."""
        provider_configs = self.config.get("llm_providers", {})
        
        # Initialize OpenAI provider
        openai_config = provider_configs.get("openai", {})
        if openai_config.get("enabled", True):
            api_key = openai_config.get("api_key") or os.getenv("OPENAI_API_KEY")
            if api_key:
                try:
                    self.providers["openai"] = OpenAIProvider(api_key)
                    logger.info("OpenAI provider initialized successfully")
                except Exception as e:
                    logger.error(f"Failed to initialize OpenAI provider: {e}")
            else:
                logger.warning("OpenAI API key not found in config or environment")
        
        # Initialize Chutes.ai provider
        chutes_config = provider_configs.get("chutes", {})
        if chutes_config.get("enabled", False):
            api_key = chutes_config.get("api_key") or os.getenv("CHUTES_API_KEY")
            base_url = chutes_config.get("base_url", "https://llm.chutes.ai")
            if api_key:
                try:
                    self.providers["chutes"] = ChutesAIProvider(api_key, base_url)
                    logger.info("Chutes.ai provider initialized successfully")
                except Exception as e:
                    logger.error(f"Failed to initialize Chutes.ai provider: {e}")
            else:
                logger.warning("Chutes.ai API key not found in config or environment")
    
    def get_provider(self, provider_name: str) -> Optional[LLMProvider]:
        """
        Get a specific provider by name.
        
        Args:
            provider_name: Name of the provider
            
        Returns:
            LLMProvider instance or None if not available
        """
        return self.providers.get(provider_name)
    
    def get_available_providers(self) -> List[str]:
        """
        Get list of available provider names.
        
        Returns:
            List of provider names
        """
        return list(self.providers.keys())
    
    def select_provider_for_agent(self, agent_type: str, **kwargs) -> Tuple[str, str]:
        """
        Select the best provider and model for a specific agent.

        Args:
            agent_type: Type of agent (e.g., 'social_analyst', 'market_analyst')
            **kwargs: Additional selection criteria

        Returns:
            Tuple of (provider_name, model_name)
        """
        model_selection = self.config.get("model_selection", {})
        agent_preferences = model_selection.get("agent_preferences", {})

        # Get agent-specific preferences
        agent_config = agent_preferences.get(agent_type, {})
        primary = agent_config.get("primary", {})

        provider_name = primary.get("provider", "openai")
        model_name = primary.get("model", "gpt-4o-mini")

        # Check if primary provider is available and healthy
        provider = self.get_provider(provider_name)
        if provider and provider.is_healthy():
            return provider_name, model_name

        # Fallback to secondary provider
        fallback = agent_config.get("fallback", {})
        fallback_provider = fallback.get("provider", "openai")
        fallback_model = fallback.get("model", "gpt-4o-mini")

        fallback_provider_instance = self.get_provider(fallback_provider)
        if fallback_provider_instance and fallback_provider_instance.is_healthy():
            logger.warning(f"Using fallback provider {fallback_provider} for {agent_type}")
            return fallback_provider, fallback_model

        # Last resort: use any available provider
        for name, provider in self.providers.items():
            if provider.is_healthy():
                models = provider.get_available_models()
                if models:
                    logger.warning(f"Using last resort provider {name} for {agent_type}")
                    return name, models[0]

        raise LLMProviderError("No healthy providers available")

    def invoke_with_provider(self, provider_name: str, model: str,
                           messages: List[Dict[str, str]], **kwargs) -> LLMResponse:
        """
        Invoke a specific provider with the given parameters.
        
        Args:
            provider_name: Name of the provider to use
            model: Model name
            messages: List of messages
            **kwargs: Additional parameters
            
        Returns:
            LLMResponse object
            
        Raises:
            LLMProviderError: If provider is not available or request fails
        """
        provider = self.get_provider(provider_name)
        if not provider:
            raise LLMProviderError(f"Provider {provider_name} not available")
        
        return provider.invoke(messages, model, **kwargs)

    def invoke_with_fallback(self, agent_type: str, messages: List[Dict[str, str]],
                           **kwargs) -> LLMResponse:
        """
        Invoke LLM with fallback logic for agent-specific requests.

        Args:
            agent_type: Type of agent making the request
            messages: List of messages
            **kwargs: Additional parameters

        Returns:
            LLMResponse object

        Raises:
            LLMProviderError: If all providers fail
        """
        provider_name, model_name = self.select_provider_for_agent(agent_type)
        return self.invoke_with_provider(provider_name, model_name, messages, **kwargs)

    def health_check_all(self) -> Dict[str, bool]:
        """
        Perform health check on all providers.
        
        Returns:
            Dictionary mapping provider names to health status
        """
        health_status = {}
        for name, provider in self.providers.items():
            try:
                health_status[name] = provider.health_check()
            except Exception as e:
                logger.error(f"Health check failed for {name}: {e}")
                health_status[name] = False
        
        return health_status
    
    def get_provider_stats(self) -> Dict[str, Dict[str, Any]]:
        """
        Get statistics for all providers.
        
        Returns:
            Dictionary with provider statistics
        """
        stats = {}
        for name, provider in self.providers.items():
            stats[name] = {
                "provider_name": provider.get_provider_name(),
                "is_healthy": provider.is_healthy(),
                "available_models": provider.get_available_models(),
                "last_health_check": getattr(provider, '_last_health_check', None)
            }
        
        return stats
    
    def add_provider(self, name: str, provider: LLMProvider) -> None:
        """
        Add a new provider to the manager.
        
        Args:
            name: Provider name
            provider: LLMProvider instance
        """
        self.providers[name] = provider
        logger.info(f"Added provider: {name}")
    
    def remove_provider(self, name: str) -> None:
        """
        Remove a provider from the manager.
        
        Args:
            name: Provider name to remove
        """
        if name in self.providers:
            del self.providers[name]
            logger.info(f"Removed provider: {name}")
    
    def update_config(self, config: Dict[str, Any]) -> None:
        """
        Update configuration and reinitialize providers if needed.
        
        Args:
            config: New configuration dictionary
        """
        self.config = config
        # Clear and reinitialize providers with new configuration
        self.providers.clear()
        self._initialize_providers()
    
    def get_model(self, model_type: str = "quick_think_llm") -> _ToolLLMWrapper:
        """
        Get an LLM instance for the specified model type.
        
        This method provides a simple interface for tool functions to get
        an LLM instance that can be invoked with messages.
        
        Args:
            model_type: Type of model ("quick_think_llm" or "deep_think_llm")
            
        Returns:
            LLM instance that supports invoke(messages) method
            
        Raises:
            LLMProviderError: If no suitable provider/model is available
        """
        # Try to use Chutes.ai provider first if available
        chutes_provider = self.get_provider("chutes")
        if chutes_provider and chutes_provider.is_healthy():
            try:
                # Get available models from Chutes provider
                models = chutes_provider.get_available_models()
                if models:
                    # Use the first available model from Chutes
                    selected_model = models[0]
                    # Return a wrapper that adapts the provider for tool usage
                    return _ToolLLMWrapper(chutes_provider, selected_model)
            except Exception as e:
                logger.warning(f"Chutes provider failed for {model_type}: {e}")
        
        # Fallback to OpenAI provider
        openai_provider = self.get_provider("openai")
        if openai_provider and openai_provider.is_healthy():
            try:
                # Get OpenAI model from config
                model_name = self.config.get(model_type, "gpt-4o-mini")
                return _ToolLLMWrapper(openai_provider, model_name)
            except Exception as e:
                logger.warning(f"OpenAI provider failed for {model_type}: {e}")
        
        # Last resort: try to create a basic OpenAI instance with env key
        try:
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key:
                openai_provider = OpenAIProvider(api_key)
                model_name = "gpt-4o-mini"
                return _ToolLLMWrapper(openai_provider, model_name)
        except Exception as fallback_e:
            logger.error(f"OpenAI fallback also failed: {fallback_e}")
        
        raise LLMProviderError(f"No LLM model available for {model_type}")
