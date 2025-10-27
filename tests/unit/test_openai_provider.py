"""
Unit tests for the OpenAI provider implementation.

This module tests the OpenAI-specific functionality including
configuration, model invocation, and error handling.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, Any, List

# Import the OpenAI provider components
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from tradingagents.providers.openai_provider import OpenAIProvider
from tradingagents.providers.base import LLMProviderConfigError, LLMProviderAPIError


class TestOpenAIProvider:
    """Test the OpenAIProvider class."""
    
    def test_initialization_success(self):
        """Test successful provider initialization."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            provider = OpenAIProvider(config)
            
            assert provider.config == config
            assert provider._client == mock_client
            mock_openai.assert_called_once_with(api_key="test-key")
    
    def test_initialization_with_base_url(self):
        """Test provider initialization with custom base URL."""
        config = {"api_key": "test-key", "base_url": "https://custom.openai.com"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            provider = OpenAIProvider(config)
            
            mock_openai.assert_called_once_with(
                api_key="test-key", 
                base_url="https://custom.openai.com"
            )
    
    def test_initialization_missing_api_key(self):
        """Test provider initialization with missing API key."""
        config = {}
        
        with pytest.raises(LLMProviderConfigError, match="api_key"):
            OpenAIProvider(config)
    
    def test_initialization_client_creation_failure(self):
        """Test provider initialization when client creation fails."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI') as mock_openai:
            mock_openai.side_effect = Exception("Client creation failed")
            
            with pytest.raises(LLMProviderConfigError, match="Failed to initialize OpenAI client"):
                OpenAIProvider(config)
    
    def test_get_models(self):
        """Test getting available models."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI'):
            provider = OpenAIProvider(config)
            models = provider.get_models()
            
            assert "quick_think" in models
            assert "deep_think" in models
            assert len(models["quick_think"]) > 0
            assert len(models["deep_think"]) > 0
            
            # Check specific models exist
            quick_model_names = [m.name for m in models["quick_think"]]
            deep_model_names = [m.name for m in models["deep_think"]]
            
            assert "gpt-4o-mini" in quick_model_names
            assert "gpt-5" in deep_model_names
            assert "o3-mini" in deep_model_names
    
    def test_invoke_success(self):
        """Test successful model invocation."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI') as mock_openai:
            # Mock the OpenAI client and response
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = "Test response"
            mock_response.usage = Mock()
            mock_response.usage.prompt_tokens = 10
            mock_response.usage.completion_tokens = 20
            mock_response.usage.total_tokens = 30
            
            mock_client.chat.completions.create.return_value = mock_response
            
            provider = OpenAIProvider(config)
            
            with patch('time.time', side_effect=[0, 1.5]):  # Mock timing
                response = provider.invoke("gpt-4o", "Test prompt", temperature=0.5)
            
            assert response.content == "Test response"
            assert response.model == "gpt-4o"
            assert response.provider == "openai"
            assert response.usage == {
                "prompt_tokens": 10,
                "completion_tokens": 20,
                "total_tokens": 30
            }
            assert response.response_time == 1.5
            
            # Verify the API was called correctly
            mock_client.chat.completions.create.assert_called_once_with(
                model="gpt-4o",
                messages=[{"role": "user", "content": "Test prompt"}],
                temperature=0.5,
                max_tokens=2048
            )
    
    def test_invoke_with_messages(self):
        """Test model invocation with custom messages."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = "Test response"
            mock_response.usage = None
            
            mock_client.chat.completions.create.return_value = mock_response
            
            provider = OpenAIProvider(config)
            
            messages = [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Hello"}
            ]
            
            response = provider.invoke("gpt-4o", messages=messages)
            
            mock_client.chat.completions.create.assert_called_once_with(
                model="gpt-4o",
                messages=messages,
                temperature=0.7,
                max_tokens=2048
            )
    
    def test_invoke_no_client(self):
        """Test invocation when client is not initialized."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI'):
            provider = OpenAIProvider(config)
            provider._client = None  # Simulate uninitialized client
            
            with pytest.raises(LLMProviderAPIError, match="OpenAI client not initialized"):
                provider.invoke("gpt-4o", "Test prompt")
    
    def test_invoke_api_error(self):
        """Test invocation when OpenAI API raises an error."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            # Mock OpenAI API error
            import openai
            mock_client.chat.completions.create.side_effect = openai.APIError("API Error")
            
            provider = OpenAIProvider(config)
            
            with pytest.raises(LLMProviderAPIError, match="OpenAI API error"):
                provider.invoke("gpt-4o", "Test prompt")
    
    def test_invoke_rate_limit_error(self):
        """Test invocation when OpenAI API raises rate limit error."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            # Mock OpenAI rate limit error
            import openai
            mock_client.chat.completions.create.side_effect = openai.RateLimitError("Rate limit exceeded")
            
            provider = OpenAIProvider(config)
            
            with pytest.raises(LLMProviderAPIError, match="OpenAI rate limit exceeded"):
                provider.invoke("gpt-4o", "Test prompt")
    
    def test_invoke_authentication_error(self):
        """Test invocation when OpenAI API raises authentication error."""
        config = {"api_key": "invalid-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            # Mock OpenAI authentication error
            import openai
            mock_client.chat.completions.create.side_effect = openai.AuthenticationError("Invalid API key")
            
            provider = OpenAIProvider(config)
            
            with pytest.raises(LLMProviderAPIError, match="OpenAI authentication error"):
                provider.invoke("gpt-4o", "Test prompt")
    
    def test_get_embedding_success(self):
        """Test successful embedding generation."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            mock_response = Mock()
            mock_response.data = [Mock()]
            mock_response.data[0].embedding = [0.1, 0.2, 0.3]
            
            mock_client.embeddings.create.return_value = mock_response
            
            provider = OpenAIProvider(config)
            
            embedding = provider.get_embedding("Test text")
            
            assert embedding == [0.1, 0.2, 0.3]
            
            mock_client.embeddings.create.assert_called_once_with(
                model="text-embedding-ada-002",
                input="Test text"
            )
    
    def test_get_embedding_custom_model(self):
        """Test embedding generation with custom model."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            mock_response = Mock()
            mock_response.data = [Mock()]
            mock_response.data[0].embedding = [0.4, 0.5, 0.6]
            
            mock_client.embeddings.create.return_value = mock_response
            
            provider = OpenAIProvider(config)
            
            embedding = provider.get_embedding("Test text", model="custom-embedding-model")
            
            assert embedding == [0.4, 0.5, 0.6]
            
            mock_client.embeddings.create.assert_called_once_with(
                model="custom-embedding-model",
                input="Test text"
            )
    
    def test_get_embedding_no_client(self):
        """Test embedding generation when client is not initialized."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI'):
            provider = OpenAIProvider(config)
            provider._client = None  # Simulate uninitialized client
            
            with pytest.raises(LLMProviderAPIError, match="OpenAI client not initialized"):
                provider.get_embedding("Test text")
    
    def test_get_embedding_api_error(self):
        """Test embedding generation when OpenAI API raises an error."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            # Mock OpenAI API error
            import openai
            mock_client.embeddings.create.side_effect = openai.APIError("API Error")
            
            provider = OpenAIProvider(config)
            
            with pytest.raises(LLMProviderAPIError, match="OpenAI embedding API error"):
                provider.get_embedding("Test text")
    
    def test_supports_streaming(self):
        """Test that OpenAI provider supports streaming."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI'):
            provider = OpenAIProvider(config)
            assert provider.supports_streaming() is True
    
    def test_supports_embeddings(self):
        """Test that OpenAI provider supports embeddings."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI'):
            provider = OpenAIProvider(config)
            assert provider.supports_embeddings() is True
    
    def test_get_client(self):
        """Test getting the raw OpenAI client."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            provider = OpenAIProvider(config)
            
            retrieved_client = provider.get_client()
            assert retrieved_client == mock_client
    
    def test_get_client_not_initialized(self):
        """Test getting client when it's not initialized."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI'):
            provider = OpenAIProvider(config)
            provider._client = None  # Simulate uninitialized client
            
            with pytest.raises(LLMProviderAPIError, match="OpenAI client not initialized"):
                provider.get_client()
    
    def test_invoke_with_no_usage(self):
        """Test invocation when API returns no usage information."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = "Test response"
            mock_response.usage = None  # No usage information
            
            mock_client.chat.completions.create.return_value = mock_response
            
            provider = OpenAIProvider(config)
            
            response = provider.invoke("gpt-4o", "Test prompt")
            
            assert response.usage is None
    
    def test_invoke_with_empty_content(self):
        """Test invocation when API returns empty content."""
        config = {"api_key": "test-key"}
        
        with patch('tradingagents.providers.openai_provider.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = None  # Empty content
            mock_response.usage = Mock()
            mock_response.usage.prompt_tokens = 10
            mock_response.usage.completion_tokens = 0
            mock_response.usage.total_tokens = 10
            
            mock_client.chat.completions.create.return_value = mock_response
            
            provider = OpenAIProvider(config)
            
            response = provider.invoke("gpt-4o", "Test prompt")
            
            assert response.content == ""


if __name__ == "__main__":
    pytest.main([__file__])