"""
LangChain Compatibility Layer for Modern LLM Providers

This module provides a thin wrapper around the modern LLM providers
(OpenAI, Chutes.ai) to make them compatible with LangChain's ChatOpenAI interface.

This enables zero-impact integration with existing code while using the new
provider system under the hood.
"""

import logging
from typing import List, Dict, Any, Optional
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage

# Import providers (late binding to avoid circular imports)
logger = logging.getLogger(__name__)


class ChatOpenAICompatible:
    """
    LangChain-compatible wrapper around modern LLM providers.
    
    This class wraps OpenAI or Chutes.ai providers and provides the
    ChatOpenAI interface that existing code expects.
    
    **Zero-modification compatibility:** Can be used as a drop-in replacement
    for ChatOpenAI without changing any existing code.
    """
    
    def __init__(self, model: str = "gpt-4o-mini", provider: str = "openai", **kwargs):
        """
        Initialize LangChain-compatible LLM wrapper.
        
        Args:
            model: Model name (e.g., "gpt-4o-mini", "deepseek-ai/DeepSeek-V3")
            provider: Provider name ("openai" or "chutes")
            **kwargs: Additional parameters (api_key, base_url, temperature, etc.)
        """
        # Local imports to avoid circular dependencies
        from .openai_provider import OpenAIProvider
        from .chutes_provider import ChutesAIProvider
        
        self.model = model
        self.provider_name = provider.lower() if provider else "openai"
        self.kwargs = kwargs
        
        # Initialize the underlying provider
        api_key = kwargs.get("api_key") or kwargs.get("openai_api_key")
        
        if self.provider_name == "chutes":
            if not api_key:
                raise ValueError("Chutes provider requires 'api_key' parameter")
            base_url = kwargs.get("base_url", "https://llm.chutes.ai")
            self._provider = ChutesAIProvider(api_key, base_url)
            logger.info(f"Initialized Chutes provider with model: {model}")
        else:
            # Default to OpenAI
            if not api_key:
                raise ValueError("OpenAI provider requires 'api_key' or 'openai_api_key' parameter")
            # Clean up kwargs before passing to OpenAIProvider
            clean_kwargs = {k: v for k, v in kwargs.items() if k not in ['api_key', 'openai_api_key', 'base_url']}
            self._provider = OpenAIProvider(api_key, **clean_kwargs)
            self.provider_name = "openai"
            logger.info(f"Initialized OpenAI provider with model: {model}")
    
    def invoke(self, input: List[BaseMessage], **kwargs) -> BaseMessage:
        """
        Invoke the LLM with LangChain message format.
        
        This method provides full LangChain compatibility.
        
        Args:
            input: List of LangChain message objects
            **kwargs: Additional parameters (temperature, max_tokens, etc.)
            
        Returns:
            LangChain AIMessage with response content
        """
        # Convert LangChain messages to standard format
        messages = self._convert_from_langchain_messages(input)
        
        # Merge kwargs with stored kwargs (stored kwargs have lower priority)
        merged_kwargs = {**self.kwargs, **kwargs}
        merged_kwargs.pop("api_key", None)  # Don't pass api_key to invoke
        merged_kwargs.pop("openai_api_key", None)
        
        try:
            # Call the provider
            response = self._provider.invoke(messages, self.model, **merged_kwargs)
            
            # Convert response back to LangChain format
            return AIMessage(content=response.content)
            
        except Exception as e:
            error_msg = f"LLM invocation failed: {str(e)}"
            logger.error(error_msg)
            raise

    def _convert_from_langchain_messages(self, messages: List[BaseMessage]) -> List[Dict[str, str]]:
        """
        Convert LangChain message objects to standard format.
        
        Args:
            messages: List of LangChain message objects
            
        Returns:
            List of dictionaries with 'role' and 'content' keys
        """
        result = []
        for msg in messages:
            if isinstance(msg, SystemMessage):
                result.append({"role": "system", "content": msg.content})
            elif isinstance(msg, HumanMessage):
                result.append({"role": "user", "content": msg.content})
            elif isinstance(msg, AIMessage):
                result.append({"role": "assistant", "content": msg.content})
            else:
                # Fallback for other message types
                result.append({"role": "user", "content": str(msg.content)})
        
        return result
    
    @property
    def _llm_type(self) -> str:
        """Return the type of LLM."""
        return f"{self.provider_name}_{self.model}"
    
    @property
    def _identifying_params(self) -> Dict[str, Any]:
        """Return identifying parameters."""
        return {
            "model": self.model,
            "provider": self.provider_name,
        }
    
    def get_provider_name(self) -> str:
        """Get the underlying provider name."""
        return self.provider_name
    
    def health_check(self) -> bool:
        """Perform a health check on the underlying provider."""
        if hasattr(self._provider, 'health_check'):
            return self._provider.health_check()
        return True


def create_llm(
    model: str = "gpt-4o-mini",
    provider: str = "openai",
    api_key: Optional[str] = None,
    **kwargs
) -> ChatOpenAICompatible:
    """
    Factory function to create a compatible LLM instance.
    
    This replaces the need to import ChatOpenAI directly.
    
    Args:
        model: Model name
        provider: Provider name ("openai" or "chutes")
        api_key: API key for the provider
        **kwargs: Additional parameters
        
    Returns:
        ChatOpenAICompatible instance compatible with LangChain
        
    Example:
        ```python
        # Use exactly like ChatOpenAI
        llm = create_llm(model="gpt-4o-mini", api_key="sk-...")
        result = llm.invoke([HumanMessage(content="Hello")])
        ```
    """
    if api_key:
        kwargs["api_key"] = api_key
    
    return ChatOpenAICompatible(model=model, provider=provider, **kwargs)
