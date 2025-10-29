"""
Embedding Factory Function - Unified embedding provider interface

This module provides a simple factory function to create embedding instances
from different providers (OpenAI, Chutes.ai, etc.) with a unified interface.

Similar to get_llm() for chat models, this enables easy provider switching
for embeddings without code changes.
"""

import os
import logging
from typing import List, Optional

logger = logging.getLogger(__name__)


def get_embedding(
    text: str,
    provider: Optional[str] = None,
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> List[float]:
    """
    Factory function to get embeddings from different providers.
    
    Supports multiple formats:
    - get_embedding("text") → Uses default provider (OpenAI)
    - get_embedding("text", provider="openai") → Explicit provider
    - get_embedding("text", provider="chutes") → Chutes.ai provider
    - get_embedding("text", model="text-embedding-3-small") → Specific OpenAI model
    - get_embedding("text", provider="chutes", model="e5-large-v2") → Specific Chutes model
    
    Args:
        text: Text to embed
        provider: Provider name ("openai" or "chutes"), defaults to "openai"
        model: Optional model specification string
        api_key: Optional API key (auto-detected from env if not provided)
        
    Returns:
        List of float values representing the embedding
        
    Raises:
        ValueError: If provider configuration is invalid
        Exception: If embedding generation fails
        
    Examples:
        ```python
        # Default (OpenAI ada-002)
        embedding = get_embedding("financial analysis")
        
        # Explicit OpenAI model
        embedding = get_embedding(
            "financial analysis",
            model="text-embedding-3-small"
        )
        
        # Cost-optimized Chutes.ai
        embedding = get_embedding(
            "financial analysis",
            provider="chutes",
            model="e5-large-v2"
        )
        ```
    """
    # Set defaults
    provider_name = (provider or os.getenv("EMBEDDING_PROVIDER", "openai")).lower().strip()
    
    # OpenAI embeddings
    if provider_name == "openai":
        return _get_openai_embedding(text, model=model, api_key=api_key)
    
    # Chutes.ai embeddings
    elif provider_name == "chutes":
        return _get_chutes_embedding(text, model=model, api_key=api_key)
    
    else:
        raise ValueError(f"Unknown embedding provider: {provider_name}. Must be 'openai' or 'chutes'")


def _get_openai_embedding(
    text: str,
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> List[float]:
    """
    Get embedding from OpenAI.
    
    Args:
        text: Text to embed
        model: OpenAI model name (defaults to text-embedding-ada-002)
        api_key: OpenAI API key (auto-detected if not provided)
        
    Returns:
        List of float values representing the embedding
    """
    try:
        from openai import OpenAI
    except ImportError:
        raise ImportError("openai package is required for OpenAI embeddings. Install with: pip install openai")
    
    # Get API key
    if not api_key:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError(
                "OpenAI API key not found. Set OPENAI_API_KEY environment variable "
                "or pass api_key parameter"
            )
    
    # Default model
    embedding_model = model or "text-embedding-ada-002"
    
    try:
        client = OpenAI(api_key=api_key)
        response = client.embeddings.create(
            model=embedding_model,
            input=text
        )
        
        logger.debug(
            f"Generated OpenAI embedding using {embedding_model} "
            f"(dimension: {len(response.data[0].embedding)})"
        )
        
        return response.data[0].embedding
        
    except Exception as e:
        logger.error(f"Failed to generate OpenAI embedding: {e}")
        raise


def _get_chutes_embedding(
    text: str,
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> List[float]:
    """
    Get embedding from Chutes.ai.
    
    Args:
        text: Text to embed
        model: Chutes embedding model name (defaults to "e5-large-v2")
        api_key: Chutes API key (auto-detected if not provided)
        
    Returns:
        List of float values representing the embedding
    """
    import requests
    
    # Get API key
    if not api_key:
        api_key = os.getenv("CHUTES_API_KEY")
        if not api_key:
            raise ValueError(
                "Chutes API key not found. Set CHUTES_API_KEY environment variable "
                "or pass api_key parameter"
            )
    
    # Default model - E5-large-v2 is best for cost/quality balance
    embedding_model = model or "e5-large-v2"
    base_url = os.getenv("CHUTES_BASE_URL", "https://llm.chutes.ai")
    
    try:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        
        data = {
            "model": embedding_model,
            "input": text
        }
        
        response = requests.post(
            f"{base_url}/v1/embeddings",
            json=data,
            headers=headers,
            timeout=30
        )
        
        # Handle errors
        if response.status_code == 401:
            raise ValueError("Chutes authentication failed - check CHUTES_API_KEY")
        elif response.status_code == 404:
            raise ValueError(f"Chutes model not found: {embedding_model}")
        elif response.status_code >= 400:
            raise Exception(f"Chutes API error {response.status_code}: {response.text}")
        
        response.raise_for_status()
        
        result = response.json()
        embedding = result["data"][0]["embedding"]
        
        logger.debug(
            f"Generated Chutes embedding using {embedding_model} "
            f"(dimension: {len(embedding)})"
        )
        
        return embedding
        
    except requests.exceptions.Timeout:
        raise TimeoutError("Chutes embedding request timed out")
    except requests.exceptions.ConnectionError:
        raise ConnectionError("Failed to connect to Chutes API")
    except Exception as e:
        logger.error(f"Failed to generate Chutes embedding: {e}")
        raise


def get_embedding_dimension(
    provider: str = "openai",
    model: Optional[str] = None,
) -> int:
    """
    Get the dimension of embeddings for a given provider/model combination.
    
    Useful for allocating vectors in vector databases (Chroma, etc.)
    
    Args:
        provider: Provider name ("openai" or "chutes")
        model: Model name (optional, uses default if not provided)
        
    Returns:
        Dimension of the embedding vectors
        
    Examples:
        ```python
        # OpenAI default
        dim = get_embedding_dimension()  # 1536
        
        # OpenAI specific model
        dim = get_embedding_dimension(model="text-embedding-3-large")  # 3072
        
        # Chutes model
        dim = get_embedding_dimension("chutes", "e5-large-v2")  # 1024
        ```
    """
    dimensions = {
        # OpenAI models
        "openai": {
            "text-embedding-3-large": 3072,
            "text-embedding-3-small": 1536,
            "text-embedding-ada-002": 1536,  # Default
        },
        # Chutes.ai models
        "chutes": {
            "e5-large-v2": 1024,
            "e5-small-v2": 384,
            "nomic-embed-text-v1": 768,
            "bge-base-en-v1.5": 768,
        }
    }
    
    provider = provider.lower().strip()
    
    if provider not in dimensions:
        raise ValueError(f"Unknown provider: {provider}")
    
    if not model:
        # Return default dimension for provider
        if provider == "openai":
            return 1536  # text-embedding-ada-002 default
        elif provider == "chutes":
            return 1024  # e5-large-v2 default
    
    model_dims = dimensions.get(provider, {})
    if model not in model_dims:
        raise ValueError(f"Unknown {provider} embedding model: {model}")
    
    return model_dims[model]


def get_embedding_cost(
    provider: str = "openai",
    model: Optional[str] = None,
    tokens: int = 1_000_000,
) -> float:
    """
    Calculate cost for embeddings.
    
    Args:
        provider: Provider name ("openai" or "chutes")
        model: Model name (optional, uses default if not provided)
        tokens: Number of tokens to embed (default: 1 million)
        
    Returns:
        Cost in USD
        
    Examples:
        ```python
        # Cost for 1M tokens with OpenAI ada-002
        cost = get_embedding_cost()  # $0.10
        
        # Cost for 30M tokens with Chutes E5-large
        cost = get_embedding_cost("chutes", "e5-large-v2", tokens=30_000_000)
        # $0.15 (vs $3.00 with OpenAI!)
        ```
    """
    costs = {
        # OpenAI costs (per 1M tokens)
        "openai": {
            "text-embedding-3-large": 0.13,
            "text-embedding-3-small": 0.02,
            "text-embedding-ada-002": 0.10,  # Default
        },
        # Chutes.ai costs (per 1M tokens)
        "chutes": {
            "e5-large-v2": 0.005,
            "e5-small-v2": 0.001,
            "nomic-embed-text-v1": 0.003,
            "bge-base-en-v1.5": 0.003,
        }
    }
    
    provider = provider.lower().strip()
    
    if provider not in costs:
        raise ValueError(f"Unknown provider: {provider}")
    
    if not model:
        # Use default model
        if provider == "openai":
            model = "text-embedding-ada-002"
        elif provider == "chutes":
            model = "e5-large-v2"
    
    model_costs = costs.get(provider, {})
    if model not in model_costs:
        raise ValueError(f"Unknown {provider} embedding model: {model}")
    
    cost_per_million = model_costs[model]
    return (tokens / 1_000_000) * cost_per_million


if __name__ == "__main__":
    # Example usage
    print("Embedding Factory Function Examples")
    print("=" * 50)
    
    # Dimensions
    print("\nEmbedding Dimensions:")
    print(f"  OpenAI ada-002: {get_embedding_dimension()}")
    print(f"  OpenAI 3-small: {get_embedding_dimension(model='text-embedding-3-small')}")
    print(f"  Chutes E5-large: {get_embedding_dimension('chutes', 'e5-large-v2')}")
    
    # Costs
    print("\nEmbedding Costs (1M tokens):")
    print(f"  OpenAI ada-002: ${get_embedding_cost():.2f}")
    print(f"  OpenAI 3-small: ${get_embedding_cost(model='text-embedding-3-small'):.2f}")
    print(f"  Chutes E5-large: ${get_embedding_cost('chutes', 'e5-large-v2'):.2f}")
    
    # Cost comparison for 30M tokens (1M embeddings/day for a month)
    print("\nMonthly Cost for 1M Daily Embeddings (30M tokens):")
    monthly_tokens = 30_000_000
    print(f"  OpenAI ada-002: ${get_embedding_cost(tokens=monthly_tokens):.2f}")
    print(f"  Chutes E5-large: ${get_embedding_cost('chutes', 'e5-large-v2', tokens=monthly_tokens):.2f}")
    print(f"  Savings: {(3.0 / 0.15):.0f}x cheaper!")
