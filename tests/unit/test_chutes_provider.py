"""
Unit tests for Chutes.ai provider implementation.

This module tests Chutes.ai-specific functionality including
configuration, model invocation, and error handling.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, Any, List
import requests
import time

# Import Chutes provider components
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from tradingagents.providers.chutes_provider import ChutesProvider
from tradingagents.providers.base import LLMProviderConfigError, LLMProviderAPIError


class TestChutesProvider:
    """Test ChutesProvider class."""
    
    def test_initialization_success(self):
        """Test successful provider initialization."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            provider = ChutesProvider(config)
            
            assert provider.config == config
            assert provider._session == mock_session
            assert provider.base_url == "https://api.chutes.ai"
            
            # Verify session headers were set
            expected_headers = {
                "Authorization": "Bearer test-key",
                "Content-Type": "application/json",
                "User-Agent": "AlpacaTradingAgent/1.0"
            }
            mock_session.headers.update.assert_called_once_with(expected_headers)
    
    def test_initialization_with_custom_base_url(self):
        """Test provider initialization with custom base URL."""
        config = {
            "api_key": "test-key",
            "base_url": "https://custom.chutes.ai"
        }
        
        with patch('requests.Session'):
            provider = ChutesProvider(config)
            assert provider.base_url == "https://custom.chutes.ai"
    
    def test_initialization_missing_api_key(self):
        """Test provider initialization with missing API key."""
        config = {}
        
        with pytest.raises(LLMProviderConfigError, match="api_key"):
            ChutesProvider(config)
    
    def test_initialization_invalid_base_url(self):
        """Test provider initialization with invalid base URL."""
        config = {
            "api_key": "test-key",
            "base_url": "invalid-url"
        }
        
        with pytest.raises(LLMProviderConfigError, match="base_url must start with http"):
            ChutesProvider(config)
    
    def test_get_models(self):
        """Test getting available models."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session'):
            provider = ChutesProvider(config)
            models = provider.get_models()
            
            assert "quick_think" in models
            assert "deep_think" in models
            assert len(models["quick_think"]) == 3
            assert len(models["deep_think"]) == 3
            
            # Check specific models exist
            quick_model_names = [m.name for m in models["quick_think"]]
            deep_model_names = [m.name for m in models["deep_think"]]
            
            assert "chutes-fast" in quick_model_names
            assert "chutes-quick" in quick_model_names
            assert "chutes-turbo" in quick_model_names
            assert "chutes-pro" in deep_model_names
            assert "chutes-ultra" in deep_model_names
            assert "chutes-max" in deep_model_names
            
            # Check model properties
            fast_model = next(m for m in models["quick_think"] if m.name == "chutes-fast")
            assert fast_model.provider == "chutes"
            assert fast_model.model_type == "quick_think"
            assert fast_model.max_tokens == 4096
            assert fast_model.cost_per_1k_tokens == 0.0001
    
    def test_invoke_success(self):
        """Test successful model invocation."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            # Mock successful API response
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "choices": [{
                    "message": {"content": "Test response"}
                }],
                "usage": {
                    "prompt_tokens": 10,
                    "completion_tokens": 20,
                    "total_tokens": 30
                }
            }
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(config)
            
            with patch('time.time', side_effect=[0, 1.5]):  # Mock timing
                response = provider.invoke("chutes-pro", "Test prompt", temperature=0.5)
            
            assert response.content == "Test response"
            assert response.model == "chutes-pro"
            assert response.provider == "chutes"
            assert response.usage == {
                "prompt_tokens": 10,
                "completion_tokens": 20,
                "total_tokens": 30
            }
            assert response.response_time == 1.5
            
            # Verify API was called correctly
            mock_session.post.assert_called_once()
            call_args = mock_session.post.call_args
            
            assert "https://api.chutes.ai/v1/chat/completions" in call_args[0][0]
            assert call_args[1]["timeout"] == 60
            
            # Check request data
            request_data = call_args[1]["json"]
            assert request_data["model"] == "chutes-pro"
            assert request_data["messages"] == [{"role": "user", "content": "Test prompt"}]
            assert request_data["temperature"] == 0.5
            assert request_data["max_tokens"] == 2048
    
    def test_invoke_with_additional_params(self):
        """Test model invocation with additional parameters."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "choices": [{"message": {"content": "Test response"}}],
                "usage": {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30}
            }
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(config)
            
            provider.invoke(
                "chutes-pro", 
                "Test prompt", 
                temperature=0.5,
                max_tokens=1000,
                top_p=0.9,
                frequency_penalty=0.1
            )
            
            # Check request data includes additional parameters
            call_args = mock_session.post.call_args
            request_data = call_args[1]["json"]
            
            assert request_data["temperature"] == 0.5
            assert request_data["max_tokens"] == 1000
            assert request_data["top_p"] == 0.9
            assert request_data["frequency_penalty"] == 0.1
    
    def test_invoke_authentication_error(self):
        """Test invocation when API returns authentication error."""
        config = {"api_key": "invalid-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            mock_response = Mock()
            mock_response.status_code = 401
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(config)
            
            with pytest.raises(LLMProviderAPIError, match="authentication failed"):
                provider.invoke("chutes-pro", "Test prompt")
    
    def test_invoke_rate_limit_error(self):
        """Test invocation when API returns rate limit error."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            mock_response = Mock()
            mock_response.status_code = 429
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(config)
            
            with pytest.raises(LLMProviderAPIError, match="rate limit exceeded"):
                provider.invoke("chutes-pro", "Test prompt")
    
    def test_invoke_server_error(self):
        """Test invocation when API returns server error."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            mock_response = Mock()
            mock_response.status_code = 500
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(config)
            
            with pytest.raises(LLMProviderAPIError, match="server error: 500"):
                provider.invoke("chutes-pro", "Test prompt")
    
    def test_invoke_client_error(self):
        """Test invocation when API returns client error."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            mock_response = Mock()
            mock_response.status_code = 400
            mock_response.text = "Bad request"
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(config)
            
            with pytest.raises(LLMProviderAPIError, match="client error: 400 - Bad request"):
                provider.invoke("chutes-pro", "Test prompt")
    
    def test_invoke_timeout_error(self):
        """Test invocation when request times out."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            mock_session.post.side_effect = requests.exceptions.Timeout()
            
            provider = ChutesProvider(config)
            
            with pytest.raises(LLMProviderAPIError, match="timed out"):
                provider.invoke("chutes-pro", "Test prompt")
    
    def test_invoke_connection_error(self):
        """Test invocation when connection fails."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            mock_session.post.side_effect = requests.exceptions.ConnectionError()
            
            provider = ChutesProvider(config)
            
            with pytest.raises(LLMProviderAPIError, match="Failed to connect"):
                provider.invoke("chutes-pro", "Test prompt")
    
    def test_invoke_invalid_response(self):
        """Test invocation when API returns invalid JSON."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.side_effect = ValueError("Invalid JSON")
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(config)
            
            with pytest.raises(LLMProviderAPIError, match="Invalid response"):
                provider.invoke("chutes-pro", "Test prompt")
    
    def test_invoke_missing_response_fields(self):
        """Test invocation when API response is missing required fields."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            # Mock response missing choices field
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {"usage": {}}
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(config)
            
            with pytest.raises(LLMProviderAPIError, match="Invalid response"):
                provider.invoke("chutes-pro", "Test prompt")
    
    def test_get_embedding_success(self):
        """Test successful embedding generation."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "data": [{"embedding": [0.1, 0.2, 0.3]}]
            }
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(config)
            
            embedding = provider.get_embedding("Test text")
            
            assert embedding == [0.1, 0.2, 0.3]
            
            # Verify API was called correctly
            mock_session.post.assert_called_once()
            call_args = mock_session.post.call_args
            
            assert "https://api.chutes.ai/v1/embeddings" in call_args[0][0]
            assert call_args[1]["timeout"] == 30
            
            # Check request data
            request_data = call_args[1]["json"]
            assert request_data["model"] == "chutes-embedding"
            assert request_data["input"] == "Test text"
    
    def test_get_embedding_custom_model(self):
        """Test embedding generation with custom model."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "data": [{"embedding": [0.4, 0.5, 0.6]}]
            }
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(config)
            
            embedding = provider.get_embedding("Test text", model="custom-embedding")
            
            assert embedding == [0.4, 0.5, 0.6]
            
            # Check request data
            call_args = mock_session.post.call_args
            request_data = call_args[1]["json"]
            assert request_data["model"] == "custom-embedding"
    
    def test_get_embedding_authentication_error(self):
        """Test embedding generation when API returns authentication error."""
        config = {"api_key": "invalid-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            mock_response = Mock()
            mock_response.status_code = 401
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(config)
            
            with pytest.raises(LLMProviderAPIError, match="authentication failed"):
                provider.get_embedding("Test text")
    
    def test_get_embedding_timeout_error(self):
        """Test embedding generation when request times out."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            mock_session.post.side_effect = requests.exceptions.Timeout()
            
            provider = ChutesProvider(config)
            
            with pytest.raises(LLMProviderAPIError, match="embedding request timed out"):
                provider.get_embedding("Test text")
    
    def test_supports_streaming(self):
        """Test that Chutes provider supports streaming."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session'):
            provider = ChutesProvider(config)
            assert provider.supports_streaming() is True
    
    def test_supports_embeddings(self):
        """Test that Chutes provider supports embeddings."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session'):
            provider = ChutesProvider(config)
            assert provider.supports_embeddings() is True
    
    def test_test_connection_success(self):
        """Test successful connection test."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            mock_response = Mock()
            mock_response.status_code = 200
            mock_session.get.return_value = mock_response
            
            provider = ChutesProvider(config)
            
            result = provider.test_connection()
            assert result is True
            
            mock_session.get.assert_called_once_with(
                "https://api.chutes.ai/v1/models",
                timeout=10
            )
    
    def test_test_connection_failure(self):
        """Test failed connection test."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            mock_session.get.side_effect = requests.exceptions.ConnectionError()
            
            provider = ChutesProvider(config)
            
            result = provider.test_connection()
            assert result is False
    
    def test_test_connection_http_error(self):
        """Test connection test with HTTP error."""
        config = {"api_key": "test-key"}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            mock_response = Mock()
            mock_response.status_code = 500
            mock_session.get.return_value = mock_response
            
            provider = ChutesProvider(config)
            
            result = provider.test_connection()
            assert result is False


if __name__ == "__main__":
    pytest.main([__file__])