"""
LLM Providers Module - Multi-provider LLM abstraction layer

This module provides a unified interface for integrating multiple LLM providers
including OpenAI, Chutes.ai, and others. It supports intelligent routing,
fallback mechanisms, and cost tracking.

It also includes a compatibility layer (ChatOpenAICompatible) that makes the
new providers work as drop-in replacements for ChatOpenAI.
"""

from .base import (
    LLMProvider,
    LLMProviderError,
    LLMResponse,
    ModelCapabilities,
)
from .openai_provider import OpenAIProvider
from .chutes_provider import ChutesAIProvider
from .provider_manager import ProviderManager
from .compatibility import ChatOpenAICompatible, create_llm

__all__ = [
    "LLMProvider",
    "LLMProviderError",
    "LLMResponse",
    "ModelCapabilities",
    "OpenAIProvider",
    "ChutesAIProvider",
    "ProviderManager",
    "ChatOpenAICompatible",
    "create_llm",
]
