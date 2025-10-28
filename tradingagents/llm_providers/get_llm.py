"""
LLM Factory Function - Minimal integration point

This module provides a simple factory function to create LLM instances.
It automatically detects the best approach:
- If model is "openai:*" or no provider specified → Use OpenAIProvider via ChatOpenAICompatible
- If model is "chutes:*" → Use ChutesAIProvider via ChatOpenAICompatible
- Otherwise → Use standard ChatOpenAI from LangChain

This enables ZERO-modification integration:
- Drop-in replacement for ChatOpenAI
- Automatically selects the right provider
- Maintains 100% backward compatibility
"""

import os
import logging
from typing import Optional, Any

logger = logging.getLogger(__name__)


def get_llm(model_spec: str, api_key: Optional[str] = None, **kwargs):
    """
    Factory function to get an LLM instance with minimal configuration.
    
    Supports multiple formats:
    - "gpt-4o" or "gpt-4o-mini" → OpenAI (default)
    - "openai:gpt-4o" → OpenAI (explicit)
    - "chutes:deepseek-ai/DeepSeek-V3" → Chutes.ai
    - Any other format → Falls back to ChatOpenAI directly
    
    Args:
        model_spec: Model specification string
        api_key: Optional API key (auto-detected from env if not provided)
        **kwargs: Additional parameters (temperature, max_tokens, etc.)
        
    Returns:
        LLM instance compatible with LangChain's ChatOpenAI interface
        
    Example:
        ```python
        # Use exactly like before, no code changes needed
        llm = get_llm("gpt-4o-mini")  # Detects OpenAI automatically
        llm = get_llm("chutes:deepseek-ai/DeepSeek-V3")  # Use Chutes
        llm = get_llm("gpt-4o", temperature=0.2)  # With parameters
        ```
    """
    # Parse provider and model from spec
    if ":" in model_spec:
        provider_name, model_name = model_spec.split(":", 1)
        provider_name = provider_name.lower().strip()
    else:
        # Default to OpenAI if no provider specified
        provider_name = "openai"
        model_name = model_spec
    
    # Get API key from param, env, or raise error
    if not api_key:
        if provider_name == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
        elif provider_name == "chutes":
            api_key = os.getenv("CHUTES_API_KEY")
    
    # Handle known providers with new system
    if provider_name == "openai":
        try:
            from .compatibility import ChatOpenAICompatible
            
            if not api_key:
                logger.warning("OPENAI_API_KEY not found, falling back to standard ChatOpenAI")
                from langchain_openai import ChatOpenAI
                return ChatOpenAI(model=model_name, **kwargs)
            
            logger.info(f"Using modern OpenAI provider for model: {model_name}")
            return ChatOpenAICompatible(model=model_name, provider="openai", api_key=api_key, **kwargs)
        
        except Exception as e:
            logger.warning(f"Failed to use modern provider: {e}, falling back to ChatOpenAI")
            from langchain_openai import ChatOpenAI
            return ChatOpenAI(model=model_name, api_key=api_key, **kwargs)
    
    elif provider_name == "chutes":
        try:
            from .compatibility import ChatOpenAICompatible
            
            if not api_key:
                logger.error("CHUTES_API_KEY not found")
                raise ValueError("Chutes provider requires CHUTES_API_KEY environment variable or api_key parameter")
            
            logger.info(f"Using modern Chutes provider for model: {model_name}")
            return ChatOpenAICompatible(model=model_name, provider="chutes", api_key=api_key, **kwargs)
        
        except ImportError as e:
            logger.error(f"Modern provider system not available: {e}")
            raise
    
    else:
        # Unknown provider - fall back to standard ChatOpenAI
        logger.warning(f"Unknown provider '{provider_name}', using standard ChatOpenAI")
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=model_spec, **kwargs)
