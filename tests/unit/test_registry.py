"""
Unit tests for the provider registry.

This module tests the provider registration, discovery, and instantiation
functionality provided by the ProviderRegistry class.
"""

import pytest
from unittest.mock import Mock, patch
from typing import Dict, Any, List

# Import the registry components
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from tradingagents.providers.registry import ProviderRegistry
from tradingagents.providers.base import LLMProvider, LLMProviderError


class MockProvider(LLMProvider):
    """Mock provider for testing."""
    
    def _validate_config(self) -> None:
        if not self.config.get("api_key"):
            raise LLMProviderError("api_key required")
    
    def get_models(self) -> Dict[str, List]:
        return {"quick_think": [], "deep_think": []}
    
    def invoke(self, model: str, prompt: str, **kwargs):
        return Mock(content="mock response", model=model, provider="mock")
    
    def get_embedding(self, text: str, model: str = None) -> List[float]:
        return [0.1, 0.2, 0.3]


class AnotherMockProvider(LLMProvider):
    """Another mock provider for testing."""
    
    def _validate_config(self) -> None:
        pass
    
    def get_models(self) -> Dict[str, List]:
        return {"quick_think": [], "deep_think": []}
    
    def invoke(self, model: str, prompt: str, **kwargs):
        return Mock(content="another mock response", model=model, provider="another")
    
    def get_embedding(self, text: str, model: str = None) -> List[float]:
        return [0.4, 0.5, 0.6]


class TestProviderRegistry:
    """Test the ProviderRegistry class."""
    
    def setup_method(self):
        """Set up test environment before each test."""
        # Clear any existing providers and instances
        ProviderRegistry._providers.clear()
        ProviderRegistry._instances.clear()
    
    def test_register_provider_success(self):
        """Test successful provider registration."""
        ProviderRegistry.register_provider("mock", MockProvider)
        
        assert "mock" in ProviderRegistry._providers
        assert ProviderRegistry._providers["mock"] == MockProvider
    
    def test_register_provider_duplicate(self):
        """Test registering a provider with duplicate name."""
        ProviderRegistry.register_provider("mock", MockProvider)
        
        with pytest.raises(ValueError, match="Provider 'mock' is already registered"):
            ProviderRegistry.register_provider("mock", AnotherMockProvider)
    
    def test_register_provider_invalid_class(self):
        """Test registering a non-LLMProvider class."""
        class NotAProvider:
            pass
        
        with pytest.raises(TypeError, match="Provider class must inherit from LLMProvider"):
            ProviderRegistry.register_provider("invalid", NotAProvider)
    
    def test_unregister_provider(self):
        """Test unregistering a provider."""
        ProviderRegistry.register_provider("mock", MockProvider)
        assert "mock" in ProviderRegistry._providers
        
        ProviderRegistry.unregister_provider("mock")
        assert "mock" not in ProviderRegistry._providers
    
    def test_unregister_nonexistent_provider(self):
        """Test unregistering a non-existent provider (should not raise error)."""
        # Should not raise an exception
        ProviderRegistry.unregister_provider("nonexistent")
    
    def test_get_provider_class_success(self):
        """Test getting a registered provider class."""
        ProviderRegistry.register_provider("mock", MockProvider)
        
        provider_class = ProviderRegistry.get_provider_class("mock")
        assert provider_class == MockProvider
    
    def test_get_provider_class_not_found(self):
        """Test getting a non-existent provider class."""
        with pytest.raises(ValueError, match="Unknown provider: nonexistent"):
            ProviderRegistry.get_provider_class("nonexistent")
    
    def test_create_provider_success(self):
        """Test creating a provider instance."""
        ProviderRegistry.register_provider("mock", MockProvider)
        
        config = {"api_key": "test-key"}
        provider = ProviderRegistry.create_provider("mock", config)
        
        assert isinstance(provider, MockProvider)
        assert provider.config == config
    
    def test_create_provider_not_found(self):
        """Test creating a non-existent provider."""
        with pytest.raises(ValueError, match="Unknown provider: nonexistent"):
            ProviderRegistry.create_provider("nonexistent", {})
    
    def test_create_provider_config_error(self):
        """Test creating a provider with invalid config."""
        ProviderRegistry.register_provider("mock", MockProvider)
        
        with pytest.raises(LLMProviderError, match="Failed to create provider 'mock'"):
            ProviderRegistry.create_provider("mock", {})  # Missing api_key
    
    def test_get_provider_instance_singleton(self):
        """Test that get_provider_instance returns singleton instances."""
        ProviderRegistry.register_provider("mock", MockProvider)
        
        config = {"api_key": "test-key"}
        
        provider1 = ProviderRegistry.get_provider_instance("mock", config)
        provider2 = ProviderRegistry.get_provider_instance("mock", config)
        
        assert provider1 is provider2
    
    def test_get_provider_instance_different_configs(self):
        """Test that different configs create different instances."""
        ProviderRegistry.register_provider("mock", MockProvider)
        
        config1 = {"api_key": "key1"}
        config2 = {"api_key": "key2"}
        
        provider1 = ProviderRegistry.get_provider_instance("mock", config1)
        provider2 = ProviderRegistry.get_provider_instance("mock", config2)
        
        assert provider1 is not provider2
    
    def test_get_provider_instance_no_config(self):
        """Test getting instance without config when none exists."""
        ProviderRegistry.register_provider("mock", MockProvider)
        
        with pytest.raises(ValueError, match="Configuration required for first creation"):
            ProviderRegistry.get_provider_instance("mock", None)
    
    def test_list_providers(self):
        """Test listing registered providers."""
        assert ProviderRegistry.list_providers() == []
        
        ProviderRegistry.register_provider("mock", MockProvider)
        ProviderRegistry.register_provider("another", AnotherMockProvider)
        
        providers = ProviderRegistry.list_providers()
        assert len(providers) == 2
        assert "mock" in providers
        assert "another" in providers
    
    def test_provider_exists(self):
        """Test checking if provider exists."""
        assert not ProviderRegistry.provider_exists("mock")
        
        ProviderRegistry.register_provider("mock", MockProvider)
        assert ProviderRegistry.provider_exists("mock")
        assert not ProviderRegistry.provider_exists("nonexistent")
    
    def test_clear_cache(self):
        """Test clearing provider instance cache."""
        ProviderRegistry.register_provider("mock", MockProvider)
        
        config = {"api_key": "test-key"}
        ProviderRegistry.get_provider_instance("mock", config)
        
        assert len(ProviderRegistry._instances) > 0
        
        ProviderRegistry.clear_cache()
        assert len(ProviderRegistry._instances) == 0
    
    def test_get_provider_info(self):
        """Test getting provider information."""
        ProviderRegistry.register_provider("mock", MockProvider)
        
        info = ProviderRegistry.get_provider_info("mock")
        
        assert info["name"] == "mock"
        assert info["class"] == "MockProvider"
        assert "models" in info
        assert "supports_streaming" in info
        assert "supports_embeddings" in info
    
    def test_get_provider_info_not_found(self):
        """Test getting info for non-existent provider."""
        with pytest.raises(ValueError, match="Unknown provider: nonexistent"):
            ProviderRegistry.get_provider_info("nonexistent")
    
    def test_get_provider_info_with_creation_error(self):
        """Test getting provider info when instance creation fails."""
        
        class FailingProvider(LLMProvider):
            def _validate_config(self) -> None:
                raise Exception("Always fails")
            
            def get_models(self) -> Dict[str, List]:
                return {"quick_think": [], "deep_think": []}
            
            def invoke(self, model: str, prompt: str, **kwargs):
                pass
            
            def get_embedding(self, text: str, model: str = None) -> List[float]:
                return []
        
        ProviderRegistry.register_provider("failing", FailingProvider)
        
        info = ProviderRegistry.get_provider_info("failing")
        
        # Should still return info even if instance creation fails
        assert info["name"] == "failing"
        assert info["class"] == "FailingProvider"
        assert info["models"] == {"quick_think": [], "deep_think": []}
        assert info["supports_streaming"] is False
        assert info["supports_embeddings"] is True


class TestBuiltinProviders:
    """Test built-in provider registration."""
    
    def setup_method(self):
        """Set up test environment before each test."""
        # Clear any existing providers and instances
        ProviderRegistry._providers.clear()
        ProviderRegistry._instances.clear()
    
    @patch('tradingagents.providers.registry._register_builtin_providers')
    def test_builtin_providers_registration(self, mock_register):
        """Test that built-in providers are registered on import."""
        # Re-import to trigger registration
        import importlib
        import tradingagents.providers.registry
        importlib.reload(tradingagents.providers.registry)
        
        # Verify that the registration function was called
        mock_register.assert_called_once()
    
    def test_register_builtin_providers(self):
        """Test the actual builtin provider registration function."""
        from tradingagents.providers.registry import _register_builtin_providers
        
        # Clear providers first
        ProviderRegistry._providers.clear()
        
        # Register built-in providers
        _register_builtin_providers()
        
        # Check that built-in providers are registered
        assert "openai" in ProviderRegistry._providers
        assert "chutes" in ProviderRegistry._providers
        
        # Check that they are the correct classes
        from tradingagents.providers.openai_provider import OpenAIProvider
        from tradingagents.providers.chutes_provider import ChutesProvider
        
        assert ProviderRegistry._providers["openai"] == OpenAIProvider
        assert ProviderRegistry._providers["chutes"] == ChutesProvider


class TestProviderRegistryEdgeCases:
    """Test edge cases and error conditions."""
    
    def setup_method(self):
        """Set up test environment before each test."""
        ProviderRegistry._providers.clear()
        ProviderRegistry._instances.clear()
    
    def test_provider_instance_cache_key_generation(self):
        """Test cache key generation for different config types."""
        ProviderRegistry.register_provider("mock", MockProvider)
        
        config1 = {"api_key": "test-key", "timeout": 30}
        config2 = {"timeout": 30, "api_key": "test-key"}  # Same, different order
        config3 = {"api_key": "test-key", "timeout": 60}  # Different
        
        provider1 = ProviderRegistry.get_provider_instance("mock", config1)
        provider2 = ProviderRegistry.get_provider_instance("mock", config2)
        provider3 = ProviderRegistry.get_provider_instance("mock", config3)
        
        # config1 and config2 should create the same instance (same hash)
        assert provider1 is provider2
        # config3 should create a different instance
        assert provider1 is not provider3
    
    def test_provider_instance_cache_with_none_config(self):
        """Test cache behavior with None config."""
        ProviderRegistry.register_provider("mock", MockProvider)
        
        # First call with config should create instance
        config = {"api_key": "test-key"}
        provider1 = ProviderRegistry.get_provider_instance("mock", config)
        
        # Second call with None should fail (no config for first creation)
        with pytest.raises(ValueError, match="Configuration required"):
            ProviderRegistry.get_provider_instance("mock", None)
    
    def test_unregister_provider_clears_cache(self):
        """Test that unregistering a provider clears its cached instances."""
        ProviderRegistry.register_provider("mock", MockProvider)
        
        config = {"api_key": "test-key"}
        ProviderRegistry.get_provider_instance("mock", config)
        
        assert len(ProviderRegistry._instances) > 0
        
        ProviderRegistry.unregister_provider("mock")
        
        # Cache should be cleared for that provider
        # Note: Other providers' instances should remain if they exist
        assert all("mock" not in key for key in ProviderRegistry._instances.keys())


if __name__ == "__main__":
    pytest.main([__file__])