"""
Base LLM Provider interface for the trading agents system.

This module defines the abstract base class that all LLM providers must implement,
ensuring a consistent interface across different LLM services (OpenAI, Chutes.ai, etc.).
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Union
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class LLMModel:
    """Represents an LLM model with metadata."""
    name: str
    provider: str
    model_type: str  # "quick_think" or "deep_think"
    description: str = ""
    max_tokens: Optional[int] = None
    cost_per_1k_tokens: Optional[float] = None


@dataclass
class LLMResponse:
    """Represents an LLM response with metadata."""
    content: str
    model: str
    provider: str
    usage: Optional[Dict[str, int]] = None
    response_time: Optional[float] = None


class LLMProviderError(Exception):
    """Base exception for LLM provider errors."""
    pass


class LLMProviderConfigError(LLMProviderError):
    """Exception for configuration errors."""
    pass


class LLMProviderAPIError(LLMProviderError):
    """Exception for API-related errors."""
    pass


class LLMProvider(ABC):
    """
    Abstract base class for LLM providers.
    
    All LLM providers must implement this interface to ensure consistency
    across different services and enable easy switching between providers.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the LLM provider with configuration.
        
        Args:
            config: Provider-specific configuration dictionary
        """
        self.config = config
        self._validate_config()
    
    @abstractmethod
    def _validate_config(self) -> None:
        """
        Validate provider-specific configuration.
        
        Raises:
            LLMProviderConfigError: If configuration is invalid
        """
        pass
    
    @abstractmethod
    def get_models(self) -> Dict[str, List[LLMModel]]:
        """
        Get available models for this provider.
        
        Returns:
            Dictionary with keys "quick_think" and "deep_think" containing
            lists of LLMModel objects
        """
        pass
    
    @abstractmethod
    def invoke(self, model: str, prompt: str, **kwargs) -> LLMResponse:
        """
        Invoke the LLM with given prompt and model.
        
        Args:
            model: Model name to use
            prompt: Prompt to send to the LLM
            **kwargs: Additional parameters (temperature, max_tokens, etc.)
            
        Returns:
            LLMResponse object with the generated content and metadata
            
        Raises:
            LLMProviderAPIError: If API call fails
        """
        pass
    
    @abstractmethod
    def get_embedding(self, text: str, model: Optional[str] = None) -> List[float]:
        """
        Get embedding for the given text.
        
        Args:
            text: Text to embed
            model: Optional embedding model name (uses default if not specified)
            
        Returns:
            List of float values representing the embedding
            
        Raises:
            LLMProviderAPIError: If embedding generation fails
        """
        pass
    
    def test_connection(self) -> bool:
        """
        Test connection to the LLM provider.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            models = self.get_models()
            return len(models) > 0
        except Exception as e:
            logger.error(f"Connection test failed for {self.__class__.__name__}: {e}")
            return False
    
    def get_provider_name(self) -> str:
        """
        Get the provider name.
        
        Returns:
            Provider name string
        """
        return self.__class__.__name__.replace('Provider', '').lower()
    
    def supports_streaming(self) -> bool:
        """
        Check if provider supports streaming responses.
        
        Returns:
            True if streaming is supported, False otherwise
        """
        return False
    
    def supports_embeddings(self) -> bool:
        """
        Check if provider supports embeddings.
        
        Returns:
            True if embeddings are supported, False otherwise
        """
        return True
    
    def estimate_cost(self, model: str, prompt_tokens: int, completion_tokens: int) -> Optional[float]:
        """
        Estimate cost for a given model and token usage.
        
        Args:
            model: Model name
            prompt_tokens: Number of input tokens
            completion_tokens: Number of output tokens
            
        Returns:
            Estimated cost in USD, or None if cost estimation is not available
        """
        models = self.get_models()
        for model_list in models.values():
            for m in model_list:
                if m.name == model and m.cost_per_1k_tokens:
                    total_tokens = prompt_tokens + completion_tokens
                    return (total_tokens / 1000) * m.cost_per_1k_tokens
        return None