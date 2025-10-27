"""
Integration tests for Web UI provider functionality.

This module tests integration of the provider system
with the Web UI interface, including provider selection,
configuration, and user interactions.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, Any
import os
import tempfile
import yaml

# Import Web UI and provider components
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from webui.components.enhanced_config_panel import (
    create_model_dropdown,
    create_provider_selector,
    create_provider_status_card,
    get_provider_status_display,
    get_model_info_display
)
from webui.callbacks.control_callbacks import register_control_callbacks
from webui.utils.state import AppState
from tradingagents.providers.registry import ProviderRegistry
from tradingagents.providers.base import LLMProviderError


class TestWebUIProviderIntegration:
    """Test Web UI provider integration functionality."""
    
    def setup_method(self):
        """Set up test environment before each test."""
        # Clear registry
        ProviderRegistry._providers.clear()
        ProviderRegistry._instances.clear()
        
        # Register mock providers for testing
        from tests.unit.test_registry import MockProvider, AnotherMockProvider
        ProviderRegistry.register_provider("mock", MockProvider)
        ProviderRegistry.register_provider("another", AnotherMockProvider)
        
        # Initialize app state
        self.app_state = AppState()
    
    def test_create_model_dropdown_with_providers(self):
        """Test model dropdown creation with available providers."""
        with patch('webui.components.enhanced_config_panel.get_llm_config') as mock_config:
            mock_llm_config = Mock()
            mock_llm_config.get_all_available_models.return_value = {
                "mock": {
                    "quick_think": ["mock-quick", "mock-quick2"],
                    "deep_think": ["mock-deep", "mock-deep2"]
                },
                "another": {
                    "quick_think": ["another-quick"],
                    "deep_think": ["another-deep"]
                }
            }
            mock_config.return_value = mock_llm_config
            
            dropdown = create_model_dropdown("test_dropdown", "quick_think")
            
            assert dropdown is not None
            assert hasattr(dropdown, 'options')
            
            # Check that options include provider-prefixed models
            option_values = [opt.get('value', '') for opt in dropdown.options]
            assert any("mock:mock-quick" in val for val in option_values)
            assert any("another:another-quick" in val for val in option_values)
    
    def test_create_model_dropdown_fallback(self):
        """Test model dropdown creation with fallback options."""
        with patch('webui.components.enhanced_config_panel.get_llm_config') as mock_config:
            mock_llm_config = Mock()
            mock_llm_config.get_all_available_models.return_value = {}
            mock_config.return_value = mock_llm_config
            
            dropdown = create_model_dropdown("test_dropdown", "quick_think")
            
            assert dropdown is not None
            assert hasattr(dropdown, 'options')
            
            # Should have fallback OpenAI options
            option_values = [opt.get('value', '') for opt in dropdown.options]
            assert "openai:gpt-4o-mini" in option_values
            assert "openai:gpt-5-nano" in option_values
    
    def test_create_provider_selector(self):
        """Test provider selector creation."""
        with patch('webui.components.enhanced_config_panel.ProviderRegistry') as mock_registry, \
             patch('webui.components.enhanced_config_panel.get_llm_config') as mock_config:
            
            mock_registry.list_providers.return_value = ["mock", "another", "openai"]
            mock_llm_config = Mock()
            mock_llm_config.get_default_provider.return_value = "mock"
            mock_config.return_value = mock_llm_config
            
            selector = create_provider_selector("test_selector")
            
            assert selector is not None
            assert hasattr(selector, 'options')
            
            # Check that all providers are included
            option_values = [opt.get('value', '') for opt in selector.options]
            assert "mock" in option_values
            assert "another" in option_values
            assert "openai" in option_values
    
    def test_create_provider_status_card(self):
        """Test provider status card creation."""
        with patch('webui.components.enhanced_config_panel.get_llm_config') as mock_config:
            mock_llm_config = Mock()
            mock_llm_config.list_configured_providers.return_value = ["mock", "another"]
            mock_llm_config.get_default_provider.return_value = "mock"
            mock_config.return_value = mock_llm_config
            
            card = create_provider_status_card()
            
            assert card is not None
            assert hasattr(card, 'children')
    
    def test_get_provider_status_display(self):
        """Test provider status display generation."""
        with patch('webui.components.enhanced_config_panel.get_llm_config') as mock_config:
            mock_llm_config = Mock()
            mock_llm_config.list_configured_providers.return_value = ["mock", "another"]
            mock_llm_config.get_default_provider.return_value = "mock"
            mock_config.return_value = mock_llm_config
            
            status_display = get_provider_status_display()
            
            assert status_display is not None
            assert isinstance(status_display, list)
    
    def test_get_model_info_display(self):
        """Test model info display generation."""
        with patch('webui.components.enhanced_config_panel.get_llm_config') as mock_config:
            mock_llm_config = Mock()
            mock_provider = Mock()
            mock_model = Mock()
            mock_model.name = "test-model"
            mock_model.provider = "mock"
            mock_model.model_type = "quick_think"
            mock_model.description = "Test model"
            mock_model.max_tokens = 4000
            mock_model.cost_per_1k_tokens = 0.001
            mock_provider.get_models.return_value = {
                "quick_think": [mock_model]
            }
            mock_llm_config.get_provider_instance.return_value = mock_provider
            mock_config.return_value = mock_llm_config
            
            info_display = get_model_info_display("mock:test-model")
            
            assert info_display is not None
    
    def test_provider_error_handling_in_ui(self):
        """Test error handling for provider operations in UI."""
        with patch('webui.components.enhanced_config_panel.get_llm_config') as mock_config:
            mock_config.side_effect = Exception("Config error")
            
            # Should handle error gracefully and return fallback dropdown
            dropdown = create_model_dropdown("test_dropdown", "quick_think")
            
            assert dropdown is not None
            assert hasattr(dropdown, 'options')
            
            # Should have fallback options despite error
            option_values = [opt.get('value', '') for opt in dropdown.options]
            assert "openai:gpt-4o-mini" in option_values


class TestWebUIProviderCallbacks:
    """Test Web UI provider callback functionality."""
    
    def setup_method(self):
        """Set up test environment before each test."""
        ProviderRegistry._providers.clear()
        ProviderRegistry._instances.clear()
        
        from tests.unit.test_registry import MockProvider, AnotherMockProvider
        ProviderRegistry.register_provider("mock", MockProvider)
        ProviderRegistry.register_provider("another", AnotherMockProvider)
        
        self.app_state = AppState()
    
    def test_register_control_callbacks(self):
        """Test that control callbacks can be registered."""
        mock_app = Mock()
        
        # Should not raise an exception
        result = register_control_callbacks(mock_app)
        
        assert result is None
    
    def test_callback_registration_with_provider_context(self):
        """Test callback registration with provider context."""
        mock_app = Mock()
        
        # Should register callbacks without error
        register_control_callbacks(mock_app)
        
        # Verify app was configured
        assert mock_app.callback is not None


class TestWebUIProviderWorkflows:
    """Test complete Web UI provider workflows."""
    
    def setup_method(self):
        """Set up test environment before each test."""
        ProviderRegistry._providers.clear()
        ProviderRegistry._instances.clear()
        
        from tests.unit.test_registry import MockProvider, AnotherMockProvider
        ProviderRegistry.register_provider("mock", MockProvider)
        ProviderRegistry.register_provider("another", AnotherMockProvider)
        
        self.app_state = AppState()
    
    def test_complete_provider_ui_workflow(self):
        """Test complete workflow for provider configuration in UI."""
        with patch('webui.components.enhanced_config_panel.get_llm_config') as mock_config:
            mock_llm_config = Mock()
            mock_llm_config.list_configured_providers.return_value = ["mock", "another"]
            mock_llm_config.get_default_provider.return_value = "mock"
            mock_llm_config.get_all_available_models.return_value = {
                "mock": {
                    "quick_think": ["mock-quick"],
                    "deep_think": ["mock-deep"]
                },
                "another": {
                    "quick_think": ["another-quick"],
                    "deep_think": ["another-deep"]
                }
            }
            mock_config.return_value = mock_llm_config
            
            # Step 1: Create provider selector
            selector = create_provider_selector("provider_selector")
            assert selector is not None
            
            # Step 2: Create model dropdowns
            quick_dropdown = create_model_dropdown("quick_model", "quick_think")
            deep_dropdown = create_model_dropdown("deep_model", "deep_think")
            assert quick_dropdown is not None
            assert deep_dropdown is not None
            
            # Step 3: Create status display
            status_display = get_provider_status_display()
            assert status_display is not None
            
            # Step 4: Verify provider options are available
            provider_options = [opt.get('value', '') for opt in selector.options]
            assert "mock" in provider_options
            assert "another" in provider_options
            
            # Step 5: Verify model options include provider prefixes
            quick_options = [opt.get('value', '') for opt in quick_dropdown.options]
            assert any("mock:mock-quick" in opt for opt in quick_options)
            assert any("another:another-quick" in opt for opt in quick_options)
    
    def test_provider_switching_workflow(self):
        """Test workflow for switching between providers in UI."""
        with patch('webui.components.enhanced_config_panel.get_llm_config') as mock_config:
            mock_llm_config = Mock()
            mock_llm_config.get_all_available_models.side_effect = [
                {
                    "mock": {
                        "quick_think": ["mock-quick"],
                        "deep_think": ["mock-deep"]
                    }
                },
                {
                    "another": {
                        "quick_think": ["another-quick"],
                        "deep_think": ["another-deep"]
                    }
                }
            ]
            mock_config.return_value = mock_llm_config
            
            # Create dropdowns for different providers
            mock_dropdown = create_model_dropdown("mock_model", "quick_think")
            another_dropdown = create_model_dropdown("another_model", "quick_think")
            
            assert mock_dropdown is not None
            assert another_dropdown is not None
            
            # Verify both dropdowns have options
            mock_options = [opt.get('value', '') for opt in mock_dropdown.options]
            another_options = [opt.get('value', '') for opt in another_dropdown.options]
            
            assert len(mock_options) > 0
            assert len(another_options) > 0
    
    def test_error_recovery_workflow(self):
        """Test error recovery in provider configuration workflow."""
        with patch('webui.components.enhanced_config_panel.get_llm_config') as mock_config:
            # First call fails, second succeeds
            mock_config.side_effect = [
                Exception("Config error"),
                Mock(get_all_available_models=lambda: {
                    "mock": {
                        "quick_think": ["mock-quick"]
                    }
                })
            ]
            
            # First call should use fallback
            error_dropdown = create_model_dropdown("error_dropdown", "quick_think")
            assert error_dropdown is not None
            
            fallback_options = [opt.get('value', '') for opt in error_dropdown.options]
            assert "openai:gpt-4o-mini" in fallback_options
            
            # Second call should succeed
            success_dropdown = create_model_dropdown("success_dropdown", "quick_think")
            assert success_dropdown is not None


if __name__ == "__main__":
    pytest.main([__file__])