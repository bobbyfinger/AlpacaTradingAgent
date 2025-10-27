"""
Chutes.ai provider implementation for the LLM abstraction layer.

This module provides Chutes.ai-specific implementation of the LLMProvider interface,
enabling integration with the Chutes.ai LLM service while maintaining consistency
with the provider abstraction layer.
"""

import time
from typing import Dict, Any, List, Optional
import requests
from tradingagents.providers.base import LLMProvider, LLMModel, LLMResponse, LLMProviderConfigError, LLMProviderAPIError


class ChutesProvider(LLMProvider):
    """
    Chutes.ai implementation of the LLM provider interface.
    
    This provider enables integration with Chutes.ai LLM service through the
    standardized provider interface, supporting both chat completions and
    embeddings functionality.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Chutes.ai provider.
        
        Args:
            config: Configuration dictionary with api_key and optional base_url
        """
        self._session = requests.Session()
        super().__init__(config)
    
    def _validate_config(self) -> None:
        """Validate Chutes.ai provider configuration."""
        if not self.config.get("api_key"):
            raise LLMProviderConfigError("Chutes.ai provider requires 'api_key' in configuration")
        
        # Set up session headers
        self._session.headers.update({
            "Authorization": f"Bearer {self.config['api_key']}",
            "Content-Type": "application/json",
            "User-Agent": "AlpacaTradingAgent/1.0"
        })
        
        # Validate base URL - use public LLM endpoint for deployed models
        self.base_url = self.config.get("base_url", "https://llm.chutes.ai")
        if not self.base_url.startswith(("http://", "https://")):
            raise LLMProviderConfigError("base_url must start with http:// or https://")
    
    def get_models(self) -> Dict[str, List[LLMModel]]:
        """
        Get available Chutes.ai models from custom configuration.
        
        Returns:
            Dictionary with quick_think and deep_think model lists
        """
        return {
            "quick_think": [
                LLMModel(
                    name="zai-org/GLM-4.5-Air",
                    provider="chutes",
                    model_type="quick_think",
                    description="GLM-4.5-Air - Modèle chinois haute performance pour tâches rapides",
                    max_tokens=4096,
                    cost_per_1k_tokens=0.0001
                ),
                LLMModel(
                    name="meituan-longcat/LongCat-Flash-Chat-FP8",
                    provider="chutes",
                    model_type="quick_think",
                    description="LongCat Flash Chat FP8 - Ultra-rapide pour réponses instantanées",
                    max_tokens=2048,
                    cost_per_1k_tokens=0.00005
                ),
            ],
            "deep_think": [
                LLMModel(
                    name="deepseek-ai/DeepSeek-R1-0528-Qwen3-8B",
                    provider="chutes",
                    model_type="deep_think",
                    description="DeepSeek R1 0528 Qwen3 8B - Raisonnement complexe avancé",
                    max_tokens=8192,
                    cost_per_1k_tokens=0.0008
                ),
            ]
        }
    
    def invoke(self, model: str, prompt: str, **kwargs) -> LLMResponse:
        """
        Invoke Chutes.ai API with the given prompt and model.
        
        Args:
            model: Chutes.ai model name
            prompt: Prompt to send
            **kwargs: Additional parameters (temperature, max_tokens, etc.)
            
        Returns:
            LLMResponse with generated content and metadata
            
        Raises:
            LLMProviderAPIError: If API call fails
        """
        start_time = time.time()
        
        try:
            # Prepare request data
            data = {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": kwargs.get("temperature", 0.7),
                "max_tokens": kwargs.get("max_tokens", 2048),
            }
            
            # Add any additional parameters
            for key, value in kwargs.items():
                if key not in ["temperature", "max_tokens"]:
                    data[key] = value
            
            # Make API call
            response = self._session.post(
                f"{self.base_url}/v1/chat/completions",
                json=data,
                timeout=60
            )
            
            # Handle HTTP errors
            if response.status_code == 401:
                raise LLMProviderAPIError("Chutes.ai authentication failed - check API key")
            elif response.status_code == 429:
                raise LLMProviderAPIError("Chutes.ai rate limit exceeded")
            elif response.status_code >= 500:
                raise LLMProviderAPIError(f"Chutes.ai server error: {response.status_code}")
            elif response.status_code >= 400:
                raise LLMProviderAPIError(f"Chutes.ai client error: {response.status_code} - {response.text}")
            
            response.raise_for_status()
            
            # Parse response
            result = response.json()
            
            # Calculate response time
            response_time = time.time() - start_time
            
            # Extract content and usage
            content = result["choices"][0]["message"]["content"] if result.get("choices") and len(result["choices"]) > 0 and result["choices"][0].get("message") else ""
            usage = result.get("usage", {})
            
            return LLMResponse(
                content=content,
                model=model,
                provider="chutes",
                usage={
                    "prompt_tokens": usage.get("prompt_tokens", 0),
                    "completion_tokens": usage.get("completion_tokens", 0),
                    "total_tokens": usage.get("total_tokens", 0),
                },
                response_time=response_time
            )
            
        except requests.exceptions.Timeout:
            raise LLMProviderAPIError("Chutes.ai API request timed out")
        except requests.exceptions.ConnectionError:
            raise LLMProviderAPIError("Failed to connect to Chutes.ai API")
        except requests.exceptions.RequestException as e:
            raise LLMProviderAPIError(f"Chutes.ai API request failed: {e}")
        except (KeyError, ValueError) as e:
            raise LLMProviderAPIError(f"Invalid response from Chutes.ai API: {e}")
        except Exception as e:
            raise LLMProviderAPIError(f"Unexpected error invoking Chutes.ai: {e}")
    
    def get_embedding(self, text: str, model: Optional[str] = None) -> List[float]:
        """
        Get Chutes.ai embedding for the given text.
        
        Args:
            text: Text to embed
            model: Embedding model name (defaults to chutes-embedding)
            
        Returns:
            List of float values representing the embedding
            
        Raises:
            LLMProviderAPIError: If embedding generation fails
        """
        embedding_model = model or "chutes-embedding"
        
        try:
            data = {
                "model": embedding_model,
                "input": text
            }
            
            response = self._session.post(
                f"{self.base_url}/v1/embeddings",
                json=data,
                timeout=30
            )
            
            # Handle HTTP errors
            if response.status_code == 401:
                raise LLMProviderAPIError("Chutes.ai authentication failed - check API key")
            elif response.status_code >= 400:
                raise LLMProviderAPIError(f"Chutes.ai embedding error: {response.status_code} - {response.text}")
            
            response.raise_for_status()
            
            # Parse response
            result = response.json()
            return result["data"][0]["embedding"]
            
        except requests.exceptions.Timeout:
            raise LLMProviderAPIError("Chutes.ai embedding request timed out")
        except requests.exceptions.ConnectionError:
            raise LLMProviderAPIError("Failed to connect to Chutes.ai API for embedding")
        except requests.exceptions.RequestException as e:
            raise LLMProviderAPIError(f"Chutes.ai embedding request failed: {e}")
        except (KeyError, ValueError) as e:
            raise LLMProviderAPIError(f"Invalid embedding response from Chutes.ai API: {e}")
        except Exception as e:
            raise LLMProviderAPIError(f"Unexpected error generating embedding: {e}")
    
    def supports_streaming(self) -> bool:
        """Check if Chutes.ai provider supports streaming."""
        return True  # Assuming Chutes.ai supports streaming
    
    def supports_embeddings(self) -> bool:
        """Check if Chutes.ai provider supports embeddings."""
        return True
    
    def test_connection(self) -> bool:
        """
        Test connection to Chutes.ai API.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            # Try to get models as a simple connection test
            response = self._session.get(
                f"{self.base_url}/v1/models",
                timeout=10
            )
            return response.status_code == 200
        except Exception:
            return False