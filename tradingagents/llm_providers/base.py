"""
Base classes and interfaces for LLM providers.

This module defines the abstract base class and data structures
for implementing different LLM providers in the TradingAgents system.

Inspired by Example/main implementation with improvements for our use case.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import time


class LLMProviderError(Exception):
    """Exception raised when an LLM provider encounters an error."""
    pass


@dataclass
class LLMResponse:
    """Response from an LLM provider."""
    content: str
    model: str
    provider: str
    tokens_used: int
    cost: float
    latency: float
    metadata: Optional[Dict[str, Any]] = None
    input_tokens: int = 0
    output_tokens: int = 0
    input_cost: float = 0.0
    output_cost: float = 0.0


@dataclass
class ModelCapabilities:
    """Capabilities and specifications of an LLM model."""
    max_tokens: int
    supports_streaming: bool
    supports_functions: bool
    context_window: int
    model_type: str = "text"  # text, chat, completion, reasoning
    cost_per_token: Optional[float] = None
    input_cost_per_million: Optional[float] = None
    output_cost_per_million: Optional[float] = None

    def get_input_cost_per_token(self) -> float:
        """Get input cost per token with fallback."""
        if self.input_cost_per_million is not None:
            return self.input_cost_per_million / 1_000_000
        return self.cost_per_token or 0.0

    def get_output_cost_per_token(self) -> float:
        """Get output cost per token with fallback."""
        if self.output_cost_per_million is not None:
            return self.output_cost_per_million / 1_000_000
        return self.cost_per_token or 0.0


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""
    
    def __init__(self, provider_name: str):
        self.provider_name = provider_name
        self._last_health_check = None
        self._is_healthy = True
    
    @abstractmethod
    def invoke(self, messages: List[Dict[str, str]], model: str, **kwargs) -> LLMResponse:
        """
        Invoke the LLM with the given messages.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content' keys
            model: Name of the model to use
            **kwargs: Additional parameters for the model
            
        Returns:
            LLMResponse object containing the response and metadata
            
        Raises:
            LLMProviderError: If the request fails
        """
        pass
    
    @abstractmethod
    def get_available_models(self) -> List[str]:
        """
        Get list of available models for this provider.
        
        Returns:
            List of model names
        """
        pass
    
    @abstractmethod
    def get_model_capabilities(self, model: str) -> ModelCapabilities:
        """
        Get capabilities for a specific model.
        
        Args:
            model: Name of the model
            
        Returns:
            ModelCapabilities object
            
        Raises:
            LLMProviderError: If model is not available
        """
        pass
    
    @abstractmethod
    def health_check(self, force: bool = False) -> bool:
        """
        Perform a health check on the provider.
        
        Args:
            force: Force a new health check even if recently performed
        
        Returns:
            True if provider is healthy, False otherwise
        """
        pass
    
    def get_provider_name(self) -> str:
        """Get the name of this provider."""
        return self.provider_name
    
    def is_healthy(self) -> bool:
        """Check if provider is currently healthy."""
        return self._is_healthy
    
    def _calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> Tuple[float, float, float]:
        """
        Calculate cost for a request.

        Args:
            model: Name of the model used
            input_tokens: Number of input tokens used
            output_tokens: Number of output tokens used

        Returns:
            Tuple of (input_cost, output_cost, total_cost) in USD
        """
        try:
            capabilities = self.get_model_capabilities(model)
            input_cost_per_token = capabilities.get_input_cost_per_token()
            output_cost_per_token = capabilities.get_output_cost_per_token()
            input_cost = input_tokens * input_cost_per_token
            output_cost = output_tokens * output_cost_per_token
            total_cost = input_cost + output_cost
            return input_cost, output_cost, total_cost
        except Exception:
            # Fallback to default cost if capabilities not available
            # Default: $1 per 1M tokens for both input and output
            default_cost_per_token = 1.0 / 1_000_000
            input_cost = input_tokens * default_cost_per_token
            output_cost = output_tokens * default_cost_per_token
            total_cost = input_cost + output_cost
            return input_cost, output_cost, total_cost
    
    def _validate_messages(self, messages: List[Dict[str, str]]) -> None:
        """
        Validate message format.
        
        Args:
            messages: List of message dictionaries
            
        Raises:
            LLMProviderError: If messages are invalid
        """
        if not messages:
            raise LLMProviderError("Messages cannot be empty")
        
        for i, message in enumerate(messages):
            if not isinstance(message, dict):
                raise LLMProviderError(f"Message {i} must be a dictionary")
            
            if 'role' not in message:
                raise LLMProviderError(f"Message {i} missing 'role' field")
            
            if 'content' not in message:
                raise LLMProviderError(f"Message {i} missing 'content' field")
            
            if message['role'] not in ['system', 'user', 'assistant']:
                raise LLMProviderError(f"Message {i} has invalid role: {message['role']}")
