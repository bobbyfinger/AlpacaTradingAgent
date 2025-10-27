"""
Base agent class for the trading agents system.

This module provides the base agent class that integrates with the LLM provider
abstraction layer, enabling seamless migration from direct OpenAI usage to the
new provider system while maintaining backward compatibility.
"""

from typing import Dict, Any, Optional, List, Union, Callable
import logging
from tradingagents.dataflows.llm_config import get_llm_config
from tradingagents.providers.base import LLMProvider, LLMResponse, LLMProviderError

logger = logging.getLogger(__name__)


class BaseAgent:
    """
    Base class for all trading agents.
    
    This class provides a unified interface for LLM interactions through the
    provider abstraction layer, enabling easy switching between different LLM
    providers while maintaining consistent behavior.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the base agent.
        
        Args:
            config: Agent configuration dictionary
        """
        self.config = config or {}
        self.llm_config = get_llm_config()
        
        # Extract provider and model from config
        self.provider_name = self._extract_provider_name()
        self.model_name = self._extract_model_name()
        
        # Initialize provider
        self._provider: Optional[LLMProvider] = None
        self._initialize_provider()
        
        # Performance tracking
        self._call_count = 0
        self._total_tokens = 0
        self._total_cost = 0.0
    
    def _extract_provider_name(self) -> str:
        """
        Extract provider name from configuration.
        
        Returns:
            Provider name string
        """
        # Check explicit provider setting
        if "provider" in self.config:
            return self.config["provider"]
        
        # Check model setting with provider prefix (e.g., "openai:gpt-4")
        if "model" in self.config and ":" in self.config["model"]:
            return self.config["model"].split(":", 1)[0]
        
        # Use default provider
        return self.llm_config.get_default_provider()
    
    def _extract_model_name(self) -> str:
        """
        Extract model name from configuration.
        
        Returns:
            Model name string
        """
        # Check explicit model setting
        if "model" in self.config:
            model = self.config["model"]
            # Remove provider prefix if present
            if ":" in model:
                return model.split(":", 1)[1]
            return model
        
        # Use default model based on agent type
        agent_type = self.config.get("agent_type", "quick_think")
        default_model = self.llm_config.get_default_model(agent_type)
        
        # Extract just the model name (remove provider prefix)
        if ":" in default_model:
            return default_model.split(":", 1)[1]
        
        return default_model
    
    def _initialize_provider(self) -> None:
        """Initialize the LLM provider."""
        try:
            self._provider = self.llm_config.get_provider_instance(self.provider_name)
            logger.info(f"Initialized agent with provider: {self.provider_name}, model: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to initialize provider {self.provider_name}: {e}")
            raise
    
    def get_provider(self) -> LLMProvider:
        """
        Get the current LLM provider instance.
        
        Returns:
            LLMProvider instance
        """
        if self._provider is None:
            self._initialize_provider()
        return self._provider
    
    def invoke_llm(self, prompt: str, **kwargs) -> str:
        """
        Invoke the LLM with a prompt.
        
        Args:
            prompt: Prompt to send to the LLM
            **kwargs: Additional parameters for the LLM call
            
        Returns:
            Generated text response
        """
        try:
            # Merge default parameters with kwargs
            params = {
                "temperature": self.config.get("temperature", 0.7),
                "max_tokens": self.config.get("max_tokens", 2048),
            }
            params.update(kwargs)
            
            # Invoke provider
            response = self.get_provider().invoke(self.model_name, prompt, **params)
            
            # Update performance tracking
            self._update_performance_metrics(response)
            
            return response.content
            
        except LLMProviderError as e:
            logger.error(f"LLM invocation failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in LLM invocation: {e}")
            raise LLMProviderError(f"LLM invocation failed: {e}")
    
    def invoke_llm_with_messages(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """
        Invoke the LLM with a list of messages.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            **kwargs: Additional parameters for the LLM call
            
        Returns:
            Generated text response
        """
        # Convert messages to a single prompt for providers that don't support messages
        if not self.get_provider().supports_streaming():
            prompt = self._messages_to_prompt(messages)
            return self.invoke_llm(prompt, **kwargs)
        
        # Use messages directly for providers that support them
        try:
            params = {
                "temperature": self.config.get("temperature", 0.7),
                "max_tokens": self.config.get("max_tokens", 2048),
                "messages": messages,
            }
            params.update(kwargs)
            
            response = self.get_provider().invoke(self.model_name, "", **params)
            
            # Update performance tracking
            self._update_performance_metrics(response)
            
            return response.content
            
        except LLMProviderError as e:
            logger.error(f"LLM invocation with messages failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in LLM invocation with messages: {e}")
            raise LLMProviderError(f"LLM invocation with messages failed: {e}")
    
    def _messages_to_prompt(self, messages: List[Dict[str, str]]) -> str:
        """
        Convert messages list to a single prompt string.
        
        Args:
            messages: List of message dictionaries
            
        Returns:
            Combined prompt string
        """
        prompt_parts = []
        for message in messages:
            role = message.get("role", "user").upper()
            content = message.get("content", "")
            prompt_parts.append(f"{role}: {content}")
        
        return "\n\n".join(prompt_parts)
    
    def get_embedding(self, text: str, model: Optional[str] = None) -> List[float]:
        """
        Get embedding for text.
        
        Args:
            text: Text to embed
            model: Optional embedding model name
            
        Returns:
            List of float values representing the embedding
        """
        try:
            return self.get_provider().get_embedding(text, model)
        except LLMProviderError as e:
            logger.error(f"Embedding generation failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in embedding generation: {e}")
            raise LLMProviderError(f"Embedding generation failed: {e}")
    
    def switch_provider(self, provider_name: str, model: Optional[str] = None) -> None:
        """
        Switch to a different LLM provider.
        
        Args:
            provider_name: New provider name
            model: Optional new model name
        """
        old_provider = self.provider_name
        old_model = self.model_name
        
        try:
            self.provider_name = provider_name
            if model:
                self.model_name = model
            
            # Reinitialize provider
            self._initialize_provider()
            
            logger.info(f"Switched provider from {old_provider}:{old_model} to {provider_name}:{self.model_name}")
            
        except Exception as e:
            # Revert on failure
            self.provider_name = old_provider
            self.model_name = old_model
            logger.error(f"Failed to switch provider to {provider_name}: {e}")
            raise
    
    def switch_model(self, model_name: str) -> None:
        """
        Switch to a different model within the same provider.
        
        Args:
            model_name: New model name
        """
        old_model = self.model_name
        self.model_name = model_name
        
        logger.info(f"Switched model from {old_model} to {model_name}")
    
    def get_available_models(self) -> Dict[str, List[str]]:
        """
        Get available models from the current provider.
        
        Returns:
            Dictionary with quick_think and deep_think model lists
        """
        return self.llm_config.get_available_models(self.provider_name)
    
    def test_connection(self) -> bool:
        """
        Test connection to the current provider.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            return self.get_provider().test_connection()
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    def _update_performance_metrics(self, response: LLMResponse) -> None:
        """
        Update performance metrics after an LLM call.
        
        Args:
            response: LLM response object
        """
        self._call_count += 1
        
        if response.usage:
            self._total_tokens += response.usage.get("total_tokens", 0)
        
        # Estimate cost
        try:
            cost = self.get_provider().estimate_cost(
                response.model,
                response.usage.get("prompt_tokens", 0) if response.usage else 0,
                response.usage.get("completion_tokens", 0) if response.usage else 0
            )
            if cost:
                self._total_cost += cost
        except Exception:
            # Cost estimation is optional
            pass
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """
        Get performance metrics for this agent.
        
        Returns:
            Dictionary with performance metrics
        """
        return {
            "call_count": self._call_count,
            "total_tokens": self._total_tokens,
            "total_cost": self._total_cost,
            "average_tokens_per_call": self._total_tokens / max(self._call_count, 1),
            "provider": self.provider_name,
            "model": self.model_name,
        }
    
    def reset_performance_metrics(self) -> None:
        """Reset performance metrics."""
        self._call_count = 0
        self._total_tokens = 0
        self._total_cost = 0.0
    
    def get_provider_info(self) -> Dict[str, Any]:
        """
        Get information about the current provider.
        
        Returns:
            Dictionary with provider information
        """
        return self.llm_config.get_provider_info(self.provider_name)
    
    def supports_streaming(self) -> bool:
        """
        Check if the current provider supports streaming.
        
        Returns:
            True if streaming is supported, False otherwise
        """
        return self.get_provider().supports_streaming()
    
    def supports_embeddings(self) -> bool:
        """
        Check if the current provider supports embeddings.
        
        Returns:
            True if embeddings are supported, False otherwise
        """
        return self.get_provider().supports_embeddings()


class LegacyAgentWrapper(BaseAgent):
    """
    Wrapper class for migrating legacy agents to the new provider system.
    
    This class provides backward compatibility for agents that were originally
    designed to work directly with OpenAI, allowing them to work with the
    new provider system without code changes.
    """
    
    def __init__(self, legacy_llm, config: Optional[Dict[str, Any]] = None):
        """
        Initialize legacy agent wrapper.
        
        Args:
            legacy_llm: Legacy OpenAI client instance
            config: Agent configuration
        """
        super().__init__(config)
        self.legacy_llm = legacy_llm
    
    def invoke_legacy(self, prompt: str, **kwargs) -> str:
        """
        Invoke using legacy OpenAI client for backward compatibility.
        
        Args:
            prompt: Prompt to send
            **kwargs: Additional parameters
            
        Returns:
            Generated text response
        """
        try:
            # Try to use legacy client first
            if hasattr(self.legacy_llm, 'chat'):
                response = self.legacy_llm.chat.completions.create(
                    model=self.model_name,
                    messages=[{"role": "user", "content": prompt}],
                    **kwargs
                )
                return response.choices[0].message.content
            else:
                # Fallback to new provider system
                return self.invoke_llm(prompt, **kwargs)
                
        except Exception as e:
            logger.warning(f"Legacy invocation failed, falling back to provider system: {e}")
            return self.invoke_llm(prompt, **kwargs)


def create_agent(agent_type: str, config: Optional[Dict[str, Any]] = None) -> BaseAgent:
    """
    Factory function to create agents with proper configuration.
    
    Args:
        agent_type: Type of agent (trader, analyst, risk_manager, etc.)
        config: Agent configuration
        
    Returns:
        Configured BaseAgent instance
    """
    agent_config = config or {}
    agent_config["agent_type"] = agent_type
    
    return BaseAgent(agent_config)