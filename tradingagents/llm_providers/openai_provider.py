"""
OpenAI provider implementation for the LLM abstraction layer.

This module wraps the existing OpenAI functionality to conform to the
LLMProvider interface, maintaining backward compatibility.
"""

import time
import logging
from typing import List, Dict, Any, Optional, Tuple
from langchain_openai import ChatOpenAI
from pydantic import SecretStr

from .base import LLMProvider, LLMResponse, ModelCapabilities, LLMProviderError

logger = logging.getLogger(__name__)


class OpenAIProvider(LLMProvider):
    """OpenAI provider implementation."""
    
    def __init__(self, api_key: str, **kwargs):
        """
        Initialize OpenAI provider.
        
        Args:
            api_key: OpenAI API key
            **kwargs: Additional parameters for ChatOpenAI
        """
        super().__init__("openai")
        self.api_key = api_key
        # ChatOpenAI accepts api_key as SecretStr
        if not isinstance(api_key, SecretStr):
            api_key_secret = SecretStr(api_key)
        else:
            api_key_secret = api_key
        self.client = ChatOpenAI(api_key=api_key_secret, **kwargs)
        
        # Model capabilities mapping
        self._model_capabilities = {
            "gpt-4o-mini": ModelCapabilities(
                max_tokens=16384,
                supports_streaming=True,
                supports_functions=True,
                context_window=128000,
                model_type="chat",
                input_cost_per_million=0.15,   # $0.15 per 1M input tokens
                output_cost_per_million=0.60,  # $0.60 per 1M output tokens
            ),
            "gpt-4o": ModelCapabilities(
                max_tokens=4096,
                supports_streaming=True,
                supports_functions=True,
                context_window=128000,
                model_type="chat",
                input_cost_per_million=2.50,   # $2.50 per 1M input tokens
                output_cost_per_million=10.00, # $10.00 per 1M output tokens
            ),
            "o3-mini": ModelCapabilities(
                max_tokens=65536,
                supports_streaming=False,
                supports_functions=True,
                context_window=128000,
                model_type="reasoning",
                input_cost_per_million=1.10,   # $1.10 per 1M input tokens
                output_cost_per_million=4.40,  # $4.40 per 1M output tokens
            ),
            "gpt-3.5-turbo": ModelCapabilities(
                max_tokens=4096,
                supports_streaming=True,
                supports_functions=True,
                context_window=16384,
                model_type="chat",
                input_cost_per_million=0.50,   # $0.50 per 1M input tokens
                output_cost_per_million=1.50,  # $1.50 per 1M output tokens
            )
        }
    
    def invoke(self, messages: List[Dict[str, str]], model: str, **kwargs) -> LLMResponse:
        """
        Invoke OpenAI model with the given messages.
        
        Args:
            messages: List of message dictionaries
            model: Model name to use
            **kwargs: Additional parameters
            
        Returns:
            LLMResponse object
            
        Raises:
            LLMProviderError: If the request fails
        """
        self._validate_messages(messages)
        
        start_time = time.time()
        
        try:
            # Convert messages to LangChain format
            langchain_messages = self._convert_to_langchain_messages(messages)
            
            # Create a new ChatOpenAI instance with the specific model
            if not isinstance(self.api_key, SecretStr):
                api_key_secret = SecretStr(self.api_key)
            else:
                api_key_secret = self.api_key
            client = ChatOpenAI(
                model=model,
                api_key=api_key_secret,
                **kwargs
            )
            
            # Invoke the model
            response = client.invoke(langchain_messages)
            
            latency = time.time() - start_time
            
            # Extract content and calculate tokens/cost
            content = response.content if hasattr(response, 'content') else str(response)
            if isinstance(content, (list, dict)):
                content = str(content)  # Ensure it's a string
            
            # Get actual token usage from response if available
            usage_metadata = getattr(response, 'usage_metadata', {})
            prompt_tokens = usage_metadata.get('input_tokens', 0) or usage_metadata.get('prompt_tokens', 0)
            completion_tokens = usage_metadata.get('output_tokens', 0) or usage_metadata.get('completion_tokens', 0)
            
            # Fallback to estimation if not available
            if prompt_tokens == 0 or completion_tokens == 0:
                prompt_tokens, completion_tokens = self._estimate_tokens(messages, content, model)
            
            input_cost, output_cost, total_cost = self._calculate_cost(model, prompt_tokens, completion_tokens)
            
            return LLMResponse(
                content=content,
                model=model,
                provider=self.provider_name,
                tokens_used=prompt_tokens + completion_tokens,  # Backward compatibility
                cost=total_cost,  # Backward compatibility
                latency=latency,
                input_tokens=prompt_tokens,
                output_tokens=completion_tokens,
                input_cost=input_cost,
                output_cost=output_cost,
                metadata={
                    "response_metadata": getattr(response, 'response_metadata', {}),
                    "usage_metadata": usage_metadata
                }
            )
            
        except Exception as e:
            self._is_healthy = False
            raise LLMProviderError(f"OpenAI API error: {str(e)}")
    
    def get_available_models(self) -> List[str]:
        """Get list of available OpenAI models."""
        return list(self._model_capabilities.keys())
    
    def get_model_capabilities(self, model: str) -> ModelCapabilities:
        """
        Get capabilities for a specific OpenAI model.
        
        Args:
            model: Model name
            
        Returns:
            ModelCapabilities object
            
        Raises:
            LLMProviderError: If model is not available
        """
        if model not in self._model_capabilities:
            raise LLMProviderError(f"Model {model} not available in OpenAI provider")
        
        return self._model_capabilities[model]
    
    def health_check(self, force: bool = False) -> bool:
        """
        Perform health check with caching to avoid expensive API calls.
        
        Args:
            force: Force a new health check even if recently performed
        
        Returns:
            True if healthy, False otherwise
        """
        # Check if we have a recent health check (within last 5 minutes)
        if not force and self._last_health_check:
            time_since_check = time.time() - self._last_health_check
            if time_since_check < 300:  # 5 minutes
                return self._is_healthy
        
        try:
            # Use a simple ping-style check instead of full model invocation
            # This is much cheaper and faster
            client = self.client
            if hasattr(client, 'client') and hasattr(client.client, 'models'):
                # Try to list models as a lightweight health check
                list(client.client.models.list())
            else:
                # Fallback to minimal message test
                test_messages = [{"role": "user", "content": "ping"}]
                self.invoke(test_messages, "gpt-3.5-turbo", max_tokens=1)
            
            self._is_healthy = True
            self._last_health_check = time.time()
            return True
            
        except Exception as e:
            self._is_healthy = False
            logger.warning(f"OpenAI health check failed: {e}")
            return False
    
    def _convert_to_langchain_messages(self, messages: List[Dict[str, str]]) -> List:
        """
        Convert standard message format to LangChain message format.
        
        Args:
            messages: List of message dictionaries
            
        Returns:
            List of LangChain message objects
        """
        from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
        
        langchain_messages = []
        
        for message in messages:
            role = message["role"]
            content = message["content"]
            
            if role == "system":
                langchain_messages.append(SystemMessage(content=content))
            elif role == "user":
                langchain_messages.append(HumanMessage(content=content))
            elif role == "assistant":
                langchain_messages.append(AIMessage(content=content))
            else:
                raise LLMProviderError(f"Unknown message role: {role}")
        
        return langchain_messages
    
    def _estimate_tokens(self, messages: List[Dict[str, str]], response: str, model: str) -> Tuple[int, int]:
        """
        Estimate token count for messages and response using proper tokenization.
        
        Args:
            messages: Input messages
            response: Model response
            model: Model name for choosing appropriate encoding
            
        Returns:
            Tuple of (input_tokens, output_tokens)
        """
        try:
            # Try to use tiktoken for accurate token counting
            import tiktoken
            
            # Get the encoding for the model
            if "gpt-4" in model or "o3" in model:
                encoding = tiktoken.get_encoding("cl100k_base")
            elif "gpt-3.5" in model:
                encoding = tiktoken.get_encoding("cl100k_base")
            else:
                # Fallback encoding
                encoding = tiktoken.get_encoding("cl100k_base")
            
            # Count tokens for messages (input)
            input_tokens = 0
            for message in messages:
                # Each message follows <|start|>{role/name}\n{content}<|end|\>\n
                input_tokens += len(encoding.encode(message["content"]))
                input_tokens += 3  # every message follows <|start|>{role/name}\n{content}<|end|\>\n
                
            input_tokens += 3  # every reply is primed with <|start|>assistant<|message|>
            
            # Count tokens for response (output)
            output_tokens = len(encoding.encode(response))
            
            return input_tokens, output_tokens
            
        except ImportError:
            # Fallback to character-based estimation if tiktoken not available
            total_chars = sum(len(msg["content"]) for msg in messages) + len(response)
            estimated_total = max(1, total_chars // 4)
            # Rough estimate: assume 70% input, 30% output for chat models
            input_tokens = int(estimated_total * 0.7)
            output_tokens = estimated_total - input_tokens
            return input_tokens, output_tokens
    
    def update_model_capabilities(self, model: str, capabilities: ModelCapabilities) -> None:
        """
        Update capabilities for a model (for testing or configuration updates).
        
        Args:
            model: Model name
            capabilities: New capabilities
        """
        self._model_capabilities[model] = capabilities
