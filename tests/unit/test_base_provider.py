"""
Unit tests for the base LLM provider interface.

This module tests the abstract base class and related components
that define the provider interface.
"""

import pytest
from unittest.mock import Mock, patch
from typing import Dict, Any, List

# Import the base provider components
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from tradingagents.providers.base import (
    LLMProvider, LLMModel, LLMResponse, 
    LLMProviderError, LLMProviderConfigError, LLMProviderAPIError
)


class TestLLMModel:
    """Test the LLMModel dataclass."""
    
    def test_llm_model_creation(self):
        """Test creating an LLMModel instance."""
        model = LLMModel(
            name="test-model",
            provider="test-provider",
            model_type="quick_think",
            description="Test model",
            max_tokens=4096,
            cost_per_1k_tokens=0.001
        )
        
        assert model.name == "test-model"
        assert model.provider == "test-provider"
        assert model.model_type == "quick_think"
        assert model.description == "Test model"
        assert model.max_tokens == 4096
        assert model.cost_per_1k_tokens == 0.001
    
    def test_llm_model_defaults(self):
        """Test LLMModel with default values."""
        model = LLMModel(
            name="test-model",
            provider="test-provider",
            model_type="deep_think"
        )
        
        assert model.description == ""
        assert model.max_tokens is None
        assert model.cost_per_1k_tokens is None


class TestLLMResponse:
    """Test the LLMResponse dataclass."""
    
    def test_llm_response_creation(self):
        """Test creating an LLMResponse instance."""
        usage = {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30}
        response = LLMResponse(
            content="Test response",
            model="test-model",
            provider="test-provider",
            usage=usage,
            response_time=1.5
        )
        
        assert response.content == "Test response"
        assert response.model == "test-model"
        assert response.provider == "test-provider"
        assert response.usage == usage
        assert response.response_time == 1.5
    
    def test_llm_response_defaults(self):
        """Test LLMResponse with default values."""
        response = LLMResponse(
            content="Test response",
            model="test-model",
            provider="test-provider"
        )
        
        assert response.usage is None
        assert response.response_time is None


class TestLLMProviderExceptions:
    """Test the provider exception hierarchy."""
    
    def test_llm_provider_error(self):
        """Test base LLMProviderError."""
        error = LLMProviderError("Test error")
        assert str(error) == "Test error"
        assert isinstance(error, Exception)
    
    def test_llm_provider_config_error(self):
        """Test LLMProviderConfigError."""
        error = LLMProviderConfigError("Config error")
        assert str(error) == "Config error"
        assert isinstance(error, LLMProviderError)
    
    def test_llm_provider_api_error(self):
        """Test LLMProviderAPIError."""
        error = LLMProviderAPIError("API error")
        assert str(error) == "API error"
        assert isinstance(error, LLMProviderError)


class MockLLMProvider(LLMProvider):
    """Mock implementation of LLMProvider for testing."""
    
    def _validate_config(self) -> None:
        """Mock config validation."""
        if not self.config.get("api_key"):
            raise LLMProviderConfigError("api_key is required")
    
    def get_models(self) -> Dict[str, List[LLMModel]]:
        """Mock model retrieval."""
        return {
            "quick_think": [
                LLMModel(
                    name="mock-quick",
                    provider="mock",
                    model_type="quick_think",
                    max_tokens=4096,
                    cost_per_1k_tokens=0.001
                )
            ],
            "deep_think": [
                LLMModel(
                    name="mock-deep",
                    provider="mock",
                    model_type="deep_think",
                    max_tokens=8192,
                    cost_per_1k_tokens=0.002
                )
            ]
        }
    
    def invoke(self, model: str, prompt: str, **kwargs) -> LLMResponse:
        """Mock model invocation."""
        return LLMResponse(
            content=f"Mock response to: {prompt[:50]}...",
            model=model,
            provider="mock",
            usage={"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30},
            response_time=0.1
        )
    
    def get_embedding(self, text: str, model: str = None) -> List[float]:
        """Mock embedding generation."""
        return [0.1, 0.2, 0.3] * 128  # 384-dimensional embedding


class TestLLMProvider:
    """Test the abstract LLMProvider base class."""
    
    def test_provider_initialization(self):
        """Test provider initialization with valid config."""
        config = {"api_key": "test-key"}
        provider = MockLLMProvider(config)
        
        assert provider.config == config
    
    def test_provider_initialization_invalid_config(self):
        """Test provider initialization with invalid config."""
        config = {}  # Missing api_key
        
        with pytest.raises(LLMProviderConfigError, match="api_key is required"):
            MockLLMProvider(config)
    
    def test_get_provider_name(self):
        """Test getting provider name."""
        provider = MockLLMProvider({"api_key": "test-key"})
        assert provider.get_provider_name() == "mock"
    
    def test_supports_streaming_default(self):
        """Test default streaming support."""
        provider = MockLLMProvider({"api_key": "test-key"})
        assert provider.supports_streaming() is False
    
    def test_supports_embeddings_default(self):
        """Test default embeddings support."""
        provider = MockLLMProvider({"api_key": "test-key"})
        assert provider.supports_embeddings() is True
    
    def test_test_connection_success(self):
        """Test successful connection test."""
        provider = MockLLMProvider({"api_key": "test-key"})
        assert provider.test_connection() is True
    
    def test_test_connection_failure(self):
        """Test failed connection test."""
        provider = MockLLMProvider({"api_key": "test-key"})
        
        # Mock get_models to raise an exception
        def mock_get_models():
            raise Exception("Connection failed")
        
        provider.get_models = mock_get_models
        assert provider.test_connection() is False
    
    def test_estimate_cost(self):
        """Test cost estimation."""
        provider = MockLLMProvider({"api_key": "test-key"})
        
        # Test with known model
        cost = provider.estimate_cost("mock-quick", 100, 200)
        expected_cost = ((100 + 200) / 1000) * 0.001  # 0.0003
        assert cost == expected_cost
        
        # Test with unknown model
        cost = provider.estimate_cost("unknown-model", 100, 200)
        assert cost is None
    
    def test_invoke_method(self):
        """Test model invocation."""
        provider = MockLLMProvider({"api_key": "test-key"})
        
        response = provider.invoke("mock-quick", "Test prompt")
        
        assert response.content == "Mock response to: Test prompt..."
        assert response.model == "mock-quick"
        assert response.provider == "mock"
        assert response.usage == {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30}
        assert response.response_time == 0.1
    
    def test_get_embedding_method(self):
        """Test embedding generation."""
        provider = MockLLMProvider({"api_key": "test-key"})
        
        embedding = provider.get_embedding("Test text")
        
        assert len(embedding) == 384  # 3 * 128
        assert embedding[0] == 0.1
        assert embedding[1] == 0.2
        assert embedding[2] == 0.3
    
    def test_get_models_method(self):
        """Test model retrieval."""
        provider = MockLLMProvider({"api_key": "test-key"})
        
        models = provider.get_models()
        
        assert "quick_think" in models
        assert "deep_think" in models
        assert len(models["quick_think"]) == 1
        assert len(models["deep_think"]) == 1
        assert models["quick_think"][0].name == "mock-quick"
        assert models["deep_think"][0].name == "mock-deep"


class TestProviderInterface:
    """Test provider interface compliance."""
    
    def test_abstract_methods(self):
        """Test that LLMProvider cannot be instantiated directly."""
        config = {"api_key": "test-key"}
        
        with pytest.raises(TypeError):
            LLMProvider(config)
    
    def test_concrete_implementation(self):
        """Test that concrete implementation works."""
        config = {"api_key": "test-key"}
        provider = MockLLMProvider(config)
        
        # Test all required methods are implemented
        assert hasattr(provider, '_validate_config')
        assert hasattr(provider, 'get_models')
        assert hasattr(provider, 'invoke')
        assert hasattr(provider, 'get_embedding')
        
        # Test they are callable
        assert callable(provider._validate_config)
        assert callable(provider.get_models)
        assert callable(provider.invoke)
        assert callable(provider.get_embedding)


if __name__ == "__main__":
    pytest.main([__file__])