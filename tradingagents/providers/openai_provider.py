"""
OpenAI provider implementation for the LLM abstraction layer.

This module provides OpenAI-specific implementation of the LLMProvider interface,
maintaining backward compatibility with existing OpenAI functionality while
providing a consistent interface for the provider system.
"""

import time
from typing import Dict, Any, List, Optional
import openai
from openai import OpenAI
from .base import LLMProvider, LLMModel, LLMResponse, LLMProviderConfigError, LLMProviderAPIError


class OpenAIProvider(LLMProvider):
    """
    OpenAI implementation of the LLM provider interface.
    
    This provider maintains full backward compatibility with existing OpenAI
    functionality while providing the standardized interface for the provider
    abstraction layer.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize OpenAI provider.
        
        Args:
            config: Configuration dictionary with api_key and optional base_url
        """
        self._client: Optional[OpenAI] = None
        super().__init__(config)
    
    def _validate_config(self) -> None:
        """Validate OpenAI provider configuration."""
        if not self.config.get("api_key"):
            raise LLMProviderConfigError("OpenAI provider requires 'api_key' in configuration")
        
        # Initialize OpenAI client
        try:
            client_kwargs = {"api_key": self.config["api_key"]}
            if self.config.get("base_url"):
                client_kwargs["base_url"] = self.config["base_url"]
            
            self._client = OpenAI(**client_kwargs)
        except Exception as e:
            raise LLMProviderConfigError(f"Failed to initialize OpenAI client: {e}")
    
    def get_models(self) -> Dict[str, List[LLMModel]]:
        """
        Get available OpenAI models.
        
        Returns:
            Dictionary with quick_think and deep_think model lists
        """
        return {
            "quick_think": [
                LLMModel(
                    name="gpt-5-nano",
                    provider="openai",
                    model_type="quick_think",
                    description="Ultra-efficient model for lightweight tasks",
                    max_tokens=4096,
                    cost_per_1k_tokens=0.00015
                ),
                LLMModel(
                    name="gpt-5-mini",
                    provider="openai",
                    model_type="quick_think",
                    description="Streamlined model balancing speed and capability",
                    max_tokens=16384,
                    cost_per_1k_tokens=0.00025
                ),
                LLMModel(
                    name="gpt-4.1",
                    provider="openai",
                    model_type="quick_think",
                    description="Proven flagship model for complex operations",
                    max_tokens=8192,
                    cost_per_1k_tokens=0.003
                ),
                LLMModel(
                    name="gpt-4.1-mini",
                    provider="openai",
                    model_type="quick_think",
                    description="Compact variant with strong performance",
                    max_tokens=4096,
                    cost_per_1k_tokens=0.00015
                ),
                LLMModel(
                    name="gpt-4.1-nano",
                    provider="openai",
                    model_type="quick_think",
                    description="Minimalist model for basic automation",
                    max_tokens=2048,
                    cost_per_1k_tokens=0.00005
                ),
                LLMModel(
                    name="gpt-4o",
                    provider="openai",
                    model_type="quick_think",
                    description="Versatile model for general-purpose reasoning",
                    max_tokens=128000,
                    cost_per_1k_tokens=0.0025
                ),
                LLMModel(
                    name="gpt-4o-mini",
                    provider="openai",
                    model_type="quick_think",
                    description="Optimized for speed and efficiency in simple tasks",
                    max_tokens=128000,
                    cost_per_1k_tokens=0.00015
                ),
            ],
            "deep_think": [
                LLMModel(
                    name="gpt-5",
                    provider="openai",
                    model_type="deep_think",
                    description="Next-gen flagship model for high-complexity tasks",
                    max_tokens=32768,
                    cost_per_1k_tokens=0.015
                ),
                LLMModel(
                    name="gpt-5-mini",
                    provider="openai",
                    model_type="deep_think",
                    description="Streamlined model balancing speed and capability",
                    max_tokens=16384,
                    cost_per_1k_tokens=0.0025
                ),
                LLMModel(
                    name="gpt-5-nano",
                    provider="openai",
                    model_type="deep_think",
                    description="Ultra-efficient model for lightweight deep thinking",
                    max_tokens=4096,
                    cost_per_1k_tokens=0.00025
                ),
                LLMModel(
                    name="gpt-4.1",
                    provider="openai",
                    model_type="deep_think",
                    description="Proven flagship model for complex operations",
                    max_tokens=8192,
                    cost_per_1k_tokens=0.003
                ),
                LLMModel(
                    name="gpt-4.1-mini",
                    provider="openai",
                    model_type="deep_think",
                    description="Compact variant with strong performance",
                    max_tokens=4096,
                    cost_per_1k_tokens=0.00015
                ),
                LLMModel(
                    name="gpt-4.1-nano",
                    provider="openai",
                    model_type="deep_think",
                    description="Minimalist model for basic deep thinking",
                    max_tokens=2048,
                    cost_per_1k_tokens=0.00005
                ),
                LLMModel(
                    name="gpt-4o",
                    provider="openai",
                    model_type="deep_think",
                    description="Versatile model for general-purpose reasoning",
                    max_tokens=128000,
                    cost_per_1k_tokens=0.0025
                ),
                LLMModel(
                    name="gpt-4o-mini",
                    provider="openai",
                    model_type="deep_think",
                    description="Optimized for speed and efficiency",
                    max_tokens=128000,
                    cost_per_1k_tokens=0.00015
                ),
                LLMModel(
                    name="o3-mini",
                    provider="openai",
                    model_type="deep_think",
                    description="Compact reasoning model for complex analysis",
                    max_tokens=32768,
                    cost_per_1k_tokens=0.001
                ),
                LLMModel(
                    name="o3",
                    provider="openai",
                    model_type="deep_think",
                    description="Advanced reasoning model for deep analysis",
                    max_tokens=32768,
                    cost_per_1k_tokens=0.003
                ),
                LLMModel(
                    name="o1",
                    provider="openai",
                    model_type="deep_think",
                    description="Original reasoning model for complex tasks",
                    max_tokens=32768,
                    cost_per_1k_tokens=0.005
                ),
            ]
        }
    
    def invoke(self, model: str, prompt: str, **kwargs) -> LLMResponse:
        """
        Invoke OpenAI API with the given prompt and model.
        
        Args:
            model: OpenAI model name
            prompt: Prompt to send
            **kwargs: Additional parameters (temperature, max_tokens, etc.)
            
        Returns:
            LLMResponse with generated content and metadata
            
        Raises:
            LLMProviderAPIError: If API call fails
        """
        if not self._client:
            raise LLMProviderAPIError("OpenAI client not initialized")
        
        start_time = time.time()
        
        try:
            # Prepare messages for chat completion
            messages = [{"role": "user", "content": prompt}]
            
            # Merge with any existing messages
            if "messages" in kwargs:
                messages = kwargs.pop("messages")
            
            # Set default parameters
            params = {
                "model": model,
                "messages": messages,
                "temperature": kwargs.get("temperature", 0.7),
                "max_tokens": kwargs.get("max_tokens", 2048),
            }
            
            # Add any additional parameters
            params.update(kwargs)
            
            # Make API call
            response = self._client.chat.completions.create(**params)
            
            # Calculate response time
            response_time = time.time() - start_time
            
            # Extract content and usage
            content = response.choices[0].message.content or ""
            usage = {
                "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
                "completion_tokens": response.usage.completion_tokens if response.usage else 0,
                "total_tokens": response.usage.total_tokens if response.usage else 0,
            } if response.usage else None
            
            return LLMResponse(
                content=content,
                model=model,
                provider="openai",
                usage=usage,
                response_time=response_time
            )
            
        except openai.APIError as e:
            raise LLMProviderAPIError(f"OpenAI API error: {e}")
        except openai.RateLimitError as e:
            raise LLMProviderAPIError(f"OpenAI rate limit exceeded: {e}")
        except openai.AuthenticationError as e:
            raise LLMProviderAPIError(f"OpenAI authentication error: {e}")
        except Exception as e:
            raise LLMProviderAPIError(f"Unexpected error invoking OpenAI: {e}")
    
    def get_embedding(self, text: str, model: Optional[str] = None) -> List[float]:
        """
        Get OpenAI embedding for the given text.
        
        Args:
            text: Text to embed
            model: Embedding model name (defaults to text-embedding-ada-002)
            
        Returns:
            List of float values representing the embedding
            
        Raises:
            LLMProviderAPIError: If embedding generation fails
        """
        if not self._client:
            raise LLMProviderAPIError("OpenAI client not initialized")
        
        embedding_model = model or "text-embedding-ada-002"
        
        try:
            response = self._client.embeddings.create(
                model=embedding_model,
                input=text
            )
            return response.data[0].embedding
            
        except openai.APIError as e:
            raise LLMProviderAPIError(f"OpenAI embedding API error: {e}")
        except Exception as e:
            raise LLMProviderAPIError(f"Unexpected error generating embedding: {e}")
    
    def supports_streaming(self) -> bool:
        """Check if OpenAI provider supports streaming."""
        return True
    
    def supports_embeddings(self) -> bool:
        """Check if OpenAI provider supports embeddings."""
        return True
    
    def get_client(self) -> OpenAI:
        """
        Get the raw OpenAI client for advanced usage.
        
        Returns:
            OpenAI client instance
        """
        if not self._client:
            raise LLMProviderAPIError("OpenAI client not initialized")
        return self._client