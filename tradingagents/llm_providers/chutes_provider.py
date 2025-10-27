"""
Chutes.ai provider implementation for the LLM abstraction layer.

This module implements the Chutes.ai provider using their OpenAI-compatible API.
Includes comprehensive model catalog, retry logic with exponential backoff,
and intelligent timeout handling based on model type.
"""

import time
import logging
import requests
from typing import List, Dict, Any, Optional, Tuple

from .base import LLMProvider, LLMResponse, ModelCapabilities, LLMProviderError

logger = logging.getLogger(__name__)


class ChutesAIProvider(LLMProvider):
    """Chutes.ai provider implementation using OpenAI-compatible API."""
    
    def __init__(self, api_key: str, base_url: str = "https://llm.chutes.ai"):
        """
        Initialize Chutes.ai provider.
        
        Args:
            api_key: Chutes.ai API key
            base_url: Base URL for Chutes.ai API (default: https://llm.chutes.ai)
        """
        super().__init__("chutes")
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        
        # Model capabilities mapping for Chutes.ai models (TESTED & VERIFIED)
        self._model_capabilities = {
            # WORKING MODELS (verified with credits)
            "deepseek-ai/DeepSeek-V3.1-turbo": ModelCapabilities(
                max_tokens=32768,
                supports_streaming=True,
                supports_functions=True,
                context_window=128000,
                model_type="chat",
                input_cost_per_million=1.00,   # Estimated from $0.013 per call
                output_cost_per_million=3.00,
            ),
            "deepseek-ai/DeepSeek-V3": ModelCapabilities(
                max_tokens=32768,
                supports_streaming=True,
                supports_functions=True,
                context_window=128000,
                model_type="chat",
                input_cost_per_million=0.3,   # Estimated from $0.011 per call
                output_cost_per_million=1.20,
            ),
            "deepseek-ai/DeepSeek-R1": ModelCapabilities(
                max_tokens=32768,
                supports_streaming=True,
                supports_functions=True,
                context_window=128000,
                model_type="reasoning",
                input_cost_per_million=0.30,   # Estimated from $0.017 per call
                output_cost_per_million=1.2,
            ),
            "deepseek-ai/DeepSeek-R1-0528-Qwen3-8B": ModelCapabilities(
                max_tokens=32768,
                supports_streaming=True,
                supports_functions=True,
                context_window=128000,
                model_type="reasoning",
                input_cost_per_million=0.03,   # $0.01 per 1M (VERIFIED from Galaxy.ai)
                output_cost_per_million=0.11,  # $0.02 per 1M (VERIFIED from Galaxy.ai)
            ),
            "Qwen/Qwen3-30B-A3B-Instruct-2507": ModelCapabilities(
                max_tokens=8192,
                supports_streaming=True,
                supports_functions=False,
                context_window=128000,
                model_type="chat",
                input_cost_per_million=0.06,   # Estimated from $0.014 per call
                output_cost_per_million=0.25,
            ),
            "zai-org/GLM-4.5-Air": ModelCapabilities(
                max_tokens=8192,
                supports_streaming=True,
                supports_functions=True,  # Agentic model - supports tool calling
                context_window=128000,
                model_type="chat",
                input_cost_per_million=0.01,   # Estimated
                output_cost_per_million=0.01,
            ),
            "zai-org/GLM-4.6-FP8": ModelCapabilities(
                max_tokens=32768,
                supports_streaming=True,
                supports_functions=True,
                context_window=200000,          # 200K context window
                model_type="reasoning",          # Supports both reasoning and standard modes
                input_cost_per_million=0.60,   # $0.60 per 1M (VERIFIED from Z.ai)
                output_cost_per_million=2.20,  # $2.20 per 1M (VERIFIED from Z.ai)
            ),
            "Qwen/Qwen3-235B-A22B-Thinking-2507": ModelCapabilities(
                max_tokens=32768,
                supports_streaming=True,
                supports_functions=True,  # Reasoning model with tool calling support
                context_window=128000,
                model_type="reasoning",
                input_cost_per_million=0.11,   # Estimated
                output_cost_per_million=0.60,
            ),
            # LEGACY NAMES (kept for compatibility)
            "deepseek-r1": ModelCapabilities(
                max_tokens=32768,
                supports_streaming=True,
                supports_functions=True,
                context_window=128000,
                model_type="reasoning",
                input_cost_per_million=0.80,
                output_cost_per_million=0.80,
            ),
            "llama-3.1-70b": ModelCapabilities(
                max_tokens=8192,
                supports_streaming=True,
                supports_functions=False,
                context_window=128000,
                model_type="chat",
                input_cost_per_million=0.60,
                output_cost_per_million=0.60,
            ),
            "llama-3.1-8b": ModelCapabilities(
                max_tokens=8192,
                supports_streaming=True,
                supports_functions=False,
                context_window=128000,
                model_type="chat",
                input_cost_per_million=0.20,
                output_cost_per_million=0.20,
            ),
        }
    
    def invoke(self, messages: List[Dict[str, str]], model: str, **kwargs) -> LLMResponse:
        """
        Invoke Chutes.ai model with the given messages with retry logic.
        
        Args:
            messages: List of message dictionaries
            model: Model name to use
            **kwargs: Additional parameters
            
        Returns:
            LLMResponse object
            
        Raises:
            LLMProviderError: If the request fails after all retries
        """
        self._validate_messages(messages)
        
        start_time = time.time()
        
        # Determine timeout based on model type
        capabilities = self.get_model_capabilities(model)
        if capabilities.model_type == "reasoning":
            timeout = 180  # 3 minutes for reasoning models (they need more time)
        else:
            timeout = 90   # 90 seconds for chat models
        
        # Retry configuration
        max_retries = 3
        retry_delay = 2  # Start with 2 seconds
        
        last_exception = None
        
        for attempt in range(max_retries):
            try:
                # Prepare request payload
                payload = {
                    "model": model,
                    "messages": messages,
                    **kwargs
                }
                
                # Add thinking parameter if model supports it (GLM-4.6-FP8)
                if "thinking" in kwargs and model == "zai-org/GLM-4.6-FP8":
                    payload["thinking"] = kwargs["thinking"]
                
                # Set default parameters if not provided
                if "max_tokens" not in payload:
                    # Use higher limits for reasoning models to avoid truncation
                    # Increased to 24K for deep research mode with very large context (Portfolio Manager)
                    if capabilities.model_type == "reasoning":
                        payload["max_tokens"] = min(capabilities.max_tokens, 24576)  # 24K for reasoning models
                    else:
                        payload["max_tokens"] = min(capabilities.max_tokens, 4096)  # 4K for chat models
                
                if "temperature" not in payload:
                    payload["temperature"] = 0.7
                
                # Make API request
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                if attempt > 0:
                    logger.warning(f"Retry attempt {attempt + 1}/{max_retries} for model {model} after {retry_delay}s delay")
                
                response = requests.post(
                    f"{self.base_url}/v1/chat/completions",
                    json=payload,
                    headers=headers,
                    timeout=timeout
                )
                
                response.raise_for_status()
                response_data = response.json()
                
                latency = time.time() - start_time
                
                # Extract response content
                if "choices" not in response_data or not response_data["choices"]:
                    raise LLMProviderError("No choices in response")
                
                choice = response_data["choices"][0]
                message = choice.get("message", {})
                content = message.get("content", "")
                reasoning_content = message.get("reasoning_content", None)
                
                if not content:
                    raise LLMProviderError("Empty response content")
                
                # Extract usage information
                usage = response_data.get("usage", {})
                prompt_tokens = usage.get("prompt_tokens", 0)
                completion_tokens = usage.get("completion_tokens", 0)
                total_tokens = usage.get("total_tokens", prompt_tokens + completion_tokens)
                
                if total_tokens == 0:
                    estimated_input, estimated_output = self._estimate_tokens(messages, content, model)
                    prompt_tokens = estimated_input
                    completion_tokens = estimated_output
                    total_tokens = prompt_tokens + completion_tokens
                
                input_cost, output_cost, total_cost = self._calculate_cost(model, prompt_tokens, completion_tokens)
                
                self._is_healthy = True
                
                return LLMResponse(
                    content=content,
                    model=model,
                    provider=self.provider_name,
                    tokens_used=total_tokens,
                    cost=total_cost,
                    latency=latency,
                    input_tokens=prompt_tokens,
                    output_tokens=completion_tokens,
                    input_cost=input_cost,
                    output_cost=output_cost,
                    metadata={
                        "usage": usage,
                        "finish_reason": choice.get("finish_reason"),
                        "response_id": response_data.get("id"),
                        "reasoning_content": reasoning_content,
                        "attempts": attempt + 1  # Track how many attempts it took
                    }
                )
                
            except requests.exceptions.Timeout as e:
                last_exception = e
                logger.warning(f"Timeout on attempt {attempt + 1}/{max_retries} for model {model} (timeout: {timeout}s): {str(e)}")
                
                # Don't retry on last attempt
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
                    
            except requests.exceptions.RequestException as e:
                last_exception = e
                logger.warning(f"Request failed on attempt {attempt + 1}/{max_retries} for model {model}: {str(e)}")
                
                # Don't retry on last attempt
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
                    
            except Exception as e:
                last_exception = e
                logger.error(f"Unexpected error on attempt {attempt + 1}/{max_retries} for model {model}: {str(e)}")
                
                # Don't retry on last attempt
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
        
        # All retries exhausted
        self._is_healthy = False
        error_msg = f"Chutes.ai API request failed after {max_retries} attempts: {str(last_exception)}"
        logger.error(error_msg)
        raise LLMProviderError(error_msg)
    
    def get_available_models(self) -> List[str]:
        """Get list of available Chutes.ai models."""
        return list(self._model_capabilities.keys())
    
    def get_model_capabilities(self, model: str) -> ModelCapabilities:
        """
        Get capabilities for a specific Chutes.ai model.
        
        Args:
            model: Model name
            
        Returns:
            ModelCapabilities object
            
        Raises:
            LLMProviderError: If model is not available
        """
        if model not in self._model_capabilities:
            raise LLMProviderError(f"Model {model} not available in Chutes.ai provider")
        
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
            # Use a lightweight API check instead of full completion
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # Try to access models endpoint as a lightweight check
            response = requests.get(
                f"{self.base_url}/v1/models",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                self._is_healthy = True
                self._last_health_check = time.time()
                return True
            else:
                # If models endpoint not available, try minimal completion
                test_messages = [{"role": "user", "content": "ping"}]
                self.invoke(test_messages, "llama-3.1-8b", max_tokens=1)
                
                self._is_healthy = True
                self._last_health_check = time.time()
                return True
            
        except Exception as e:
            self._is_healthy = False
            logger.warning(f"Chutes.ai health check failed: {e}")
            return False
    
    def _estimate_tokens(self, messages: List[Dict[str, str]], response: str, model: Optional[str] = None) -> Tuple[int, int]:
        """
        Estimate token count for messages and response using proper tokenization.
        
        Args:
            messages: Input messages
            response: Model response
            model: Model name (optional, for future model-specific encoding)
            
        Returns:
            Tuple of (input_tokens, output_tokens)
        """
        try:
            # Try to use tiktoken for better estimation
            import tiktoken
            
            # Use cl100k_base encoding as a reasonable approximation for most models
            encoding = tiktoken.get_encoding("cl100k_base")
            
            # Count tokens for messages (input)
            input_tokens = 0
            for message in messages:
                input_tokens += len(encoding.encode(message["content"]))
                input_tokens += 3  # overhead per message
            
            # Count tokens for response (output)
            output_tokens = len(encoding.encode(response)) + 3  # response overhead
            
            return input_tokens, output_tokens
            
        except ImportError:
            # Fallback to character-based estimation if tiktoken not available
            total_chars = sum(len(msg["content"]) for msg in messages) + len(response)
            estimated_total = max(1, total_chars // 4)
            # Rough split: assume 70% input, 30% output for estimation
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
    
    def add_model(self, model: str, capabilities: ModelCapabilities) -> None:
        """
        Add a new model to the provider.
        
        Args:
            model: Model name
            capabilities: Model capabilities
        """
        self._model_capabilities[model] = capabilities
