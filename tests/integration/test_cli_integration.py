"""
Integration tests for CLI provider functionality.

This module tests the integration of the provider system
with the CLI interface, including provider switching,
configuration, and command execution.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, Any
import os
import tempfile
import yaml

# Import CLI and provider components
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from cli.llm_utils import (
    select_provider, 
    select_model_for_provider,
    test_provider_connection,
    configure_llm_settings,
    get_available_providers_and_models,
    get_provider_model_choices,
    select_shallow_thinking_agent,
    select_deep_thinking_agent
)
from tradingagents.providers.registry import ProviderRegistry
from tradingagents.providers.base import LLMProviderError


class TestCLIProviderIntegration:
    """Test CLI provider integration functionality."""
    
    def setup_method(self):
        """Set up test environment before each test."""
        # Clear registry
        ProviderRegistry._providers.clear()
        ProviderRegistry._instances.clear()
        
        # Register mock providers for testing
        from tests.unit.test_registry import MockProvider, AnotherMockProvider
        ProviderRegistry.register_provider("mock", MockProvider)
        ProviderRegistry.register_provider("another", AnotherMockProvider)
    
    def test_select_provider_available_providers(self):
        """Test selecting provider with available providers."""
        with patch('cli.llm_utils.questionary.select') as mock_select:
            mock_select.return_value.ask.return_value = "mock"
            
            result = select_provider()
            
            assert result == "mock"
            mock_select.assert_called_once()
            
            # Check that available providers were offered
            call_args = mock_select.call_args
            choices = call_args[1]['choices']
            provider_values = [choice.value for choice in choices]
            assert "mock" in provider_values
            assert "another" in provider_values
    
    def test_select_provider_no_providers(self):
        """Test selecting provider with no available providers."""
        ProviderRegistry._providers.clear()
        
        with patch('cli.llm_utils.questionary.select') as mock_select, \
             patch('cli.llm_utils.exit') as mock_exit:
            mock_select.return_value.ask.return_value = None
            
            select_provider()
            
            # Should call exit(1) when no provider selected
            mock_exit.assert_called_once_with(1)
    
    def test_select_model_for_provider_success(self):
        """Test selecting model for a provider."""
        with patch('cli.llm_utils.get_llm_config') as mock_config:
            mock_llm_config = Mock()
            mock_llm_config.get_available_models.return_value = {
                "quick_think": ["mock-quick", "mock-quick2"],
                "deep_think": ["mock-deep", "mock-deep2"]
            }
            mock_config.return_value = mock_llm_config
            
            with patch('cli.llm_utils.questionary.select') as mock_select:
                mock_select.return_value.ask.return_value = "mock-quick"
                
                result = select_model_for_provider("mock", "quick_think")
                
                assert result == "mock-quick"
                mock_select.assert_called_once()
    
    def test_select_model_for_provider_invalid_provider(self):
        """Test selecting model for invalid provider."""
        with patch('cli.llm_utils.get_llm_config') as mock_config:
            mock_llm_config = Mock()
            mock_llm_config.get_available_models.return_value = {}
            mock_config.return_value = mock_llm_config
            
            result = select_model_for_provider("invalid", "quick_think")
            
            assert result == ""
    
    def test_test_provider_connection_success(self):
        """Test successful provider connection test."""
        with patch('cli.llm_utils.get_llm_config') as mock_config:
            mock_llm_config = Mock()
            mock_provider = Mock()
            mock_provider.test_connection.return_value = True
            mock_llm_config.get_provider_instance.return_value = mock_provider
            mock_llm_config.is_provider_configured.return_value = True
            mock_config.return_value = mock_llm_config
            
            result = test_provider_connection("mock")
            
            assert result is True
    
    def test_test_provider_connection_failure(self):
        """Test failed provider connection test."""
        with patch('cli.llm_utils.get_llm_config') as mock_config:
            mock_llm_config = Mock()
            mock_provider = Mock()
            mock_provider.test_connection.return_value = False
            mock_llm_config.get_provider_instance.return_value = mock_provider
            mock_llm_config.is_provider_configured.return_value = True
            mock_config.return_value = mock_llm_config
            
            result = test_provider_connection("mock")
            
            assert result is False
    
    def test_test_provider_connection_not_configured(self):
        """Test provider connection test with unconfigured provider."""
        with patch('cli.llm_utils.get_llm_config') as mock_config:
            mock_llm_config = Mock()
            mock_llm_config.is_provider_configured.return_value = False
            mock_config.return_value = mock_llm_config
            
            result = test_provider_connection("mock")
            
            assert result is False
    
    def test_configure_llm_settings_success(self):
        """Test configuring LLM settings with successful selection."""
        with patch('cli.llm_utils.select_shallow_thinking_agent') as mock_shallow, \
             patch('cli.llm_utils.select_deep_thinking_agent') as mock_deep, \
             patch('cli.llm_utils.questionary.confirm') as mock_confirm:
            
            mock_shallow.return_value = "openai:gpt-4o-mini"
            mock_deep.return_value = "openai:o3-mini"
            mock_confirm.return_value.ask.return_value = True
            
            result = configure_llm_settings()
            
            assert result == {
                "quick_think_llm": "openai:gpt-4o-mini",
                "deep_think_llm": "openai:o3-mini"
            }
    
    def test_configure_llm_settings_cancelled(self):
        """Test configuring LLM settings when user cancels."""
        with patch('cli.llm_utils.select_shallow_thinking_agent') as mock_shallow, \
             patch('cli.llm_utils.select_deep_thinking_agent') as mock_deep, \
             patch('cli.llm_utils.questionary.confirm') as mock_confirm:
            
            mock_shallow.return_value = "openai:gpt-4o-mini"
            mock_deep.return_value = "openai:o3-mini"
            mock_confirm.return_value.ask.return_value = False
            
            result = configure_llm_settings()
            
            assert result == {
                "quick_think_llm": "openai:gpt-4o-mini",
                "deep_think_llm": "openai:o3-mini"
            }
    
    def test_get_available_providers_and_models_success(self):
        """Test getting available providers and models."""
        with patch('cli.llm_utils.get_llm_config') as mock_config:
            mock_llm_config = Mock()
            mock_llm_config.get_all_available_models.return_value = {
                "openai": {
                    "quick_think": ["gpt-4o-mini", "gpt-5-nano"],
                    "deep_think": ["o3-mini", "gpt-5"]
                },
                "chutes": {
                    "quick_think": ["claude-3-haiku"],
                    "deep_think": ["claude-3-sonnet"]
                }
            }
            mock_config.return_value = mock_llm_config
            
            result = get_available_providers_and_models()
            
            assert "openai" in result
            assert "chutes" in result
            assert "gpt-4o-mini" in result["openai"]["quick_think"]
            assert "claude-3-sonnet" in result["chutes"]["deep_think"]
    
    def test_get_available_providers_and_models_error(self):
        """Test getting available providers and models with error."""
        with patch('cli.llm_utils.get_llm_config') as mock_config:
            mock_config.side_effect = Exception("Config error")
            
            result = get_available_providers_and_models()
            
            # Should return fallback options
            assert "openai" in result
            assert "quick_think" in result["openai"]
            assert "deep_think" in result["openai"]
    
    def test_get_provider_model_choices_success(self):
        """Test getting provider model choices for a model type."""
        with patch('cli.llm_utils.get_available_providers_and_models') as mock_models:
            mock_models.return_value = {
                "openai": {
                    "quick_think": ["gpt-4o-mini", "gpt-5-nano"],
                    "deep_think": ["o3-mini", "gpt-5"]
                }
            }
            
            result = get_provider_model_choices("quick_think")
            
            assert len(result) == 2
            assert any("OPENAI - gpt-4o-mini" in choice.title for choice in result)
            assert any("openai:gpt-4o-mini" in choice.value for choice in result)
    
    def test_get_provider_model_choices_no_models(self):
        """Test getting provider model choices when no models available."""
        with patch('cli.llm_utils.get_available_providers_and_models') as mock_models:
            mock_models.return_value = {}
            
            result = get_provider_model_choices("quick_think")
            
            # Should return fallback options
            assert len(result) >= 2
            # Check for the expected fallback choice
            titles = [choice.title for choice in result]
            assert "OpenAI - gpt-4o-mini" in titles
    
    def test_select_shallow_thinking_agent_success(self):
        """Test selecting shallow thinking agent."""
        with patch('cli.llm_utils.get_provider_model_choices') as mock_choices, \
             patch('cli.llm_utils.questionary.select') as mock_select:
            
            mock_choices.return_value = [
                Mock(title="OPENAI - gpt-4o-mini", value="openai:gpt-4o-mini")
            ]
            mock_select.return_value.ask.return_value = "openai:gpt-4o-mini"
            
            result = select_shallow_thinking_agent()
            
            assert result == "openai:gpt-4o-mini"
    
    def test_select_shallow_thinking_agent_cancelled(self):
        """Test selecting shallow thinking agent when cancelled."""
        with patch('cli.llm_utils.get_provider_model_choices') as mock_choices, \
             patch('cli.llm_utils.questionary.select') as mock_select, \
             patch('cli.llm_utils.console.print') as mock_print:
            
            mock_choices.return_value = []
            mock_select.return_value.ask.return_value = None
            
            # Should exit with SystemExit
            with pytest.raises(SystemExit):
                select_shallow_thinking_agent()
    
    def test_select_deep_thinking_agent_success(self):
        """Test selecting deep thinking agent."""
        with patch('cli.llm_utils.get_provider_model_choices') as mock_choices, \
             patch('cli.llm_utils.questionary.select') as mock_select:
            
            mock_choices.return_value = [
                Mock(title="OPENAI - o3-mini", value="openai:o3-mini")
            ]
            mock_select.return_value.ask.return_value = "openai:o3-mini"
            
            result = select_deep_thinking_agent()
            
            assert result == "openai:o3-mini"
    
    def test_select_deep_thinking_agent_cancelled(self):
        """Test selecting deep thinking agent when cancelled."""
        with patch('cli.llm_utils.get_provider_model_choices') as mock_choices, \
             patch('cli.llm_utils.questionary.select') as mock_select, \
             patch('cli.llm_utils.console.print') as mock_print:
            
            mock_choices.return_value = []
            mock_select.return_value.ask.return_value = None
            
            # Should exit with SystemExit
            with pytest.raises(SystemExit):
                select_deep_thinking_agent()


class TestCLIProviderWorkflows:
    """Test complete CLI workflows."""
    
    def setup_method(self):
        """Set up test environment before each test."""
        ProviderRegistry._providers.clear()
        ProviderRegistry._instances.clear()
    
    def test_complete_provider_selection_workflow(self):
        """Test complete workflow from provider selection to configuration."""
        with patch('questionary.select') as mock_questionary_select, \
             patch('cli.llm_utils.get_llm_config') as mock_get_config, \
             patch('cli.llm_utils.get_available_providers_and_models') as mock_get_models, \
             patch('cli.llm_utils.test_provider_connection') as mock_test_connection:
            
            # Mock questionary.select for provider selection
            mock_provider_select = Mock()
            mock_provider_select.ask.return_value = "openai"
            mock_questionary_select.return_value = mock_provider_select
            
            # Mock config for model selection
            mock_config_instance = Mock()
            mock_config_instance.get_available_models.return_value = {
                "quick_think": ["gpt-4o-mini", "gpt-4o"],
                "deep_think": ["o3-mini", "o1-preview"]
            }
            mock_get_config.return_value = mock_config_instance
            
            # Mock model selection calls
            mock_quick_model_select = Mock()
            mock_quick_model_select.ask.return_value = "gpt-4o-mini"
            
            mock_deep_model_select = Mock()
            mock_deep_model_select.ask.return_value = "o3-mini"
            
            mock_chutes_quick_select = Mock()
            mock_chutes_quick_select.ask.return_value = "claude-3-haiku"
            
            mock_chutes_deep_select = Mock()
            mock_chutes_deep_select.ask.return_value = "claude-3-sonnet"
            
            # Create separate mocks for provider selections
            mock_openai_select = Mock()
            mock_openai_select.ask.return_value = "openai"
            
            mock_chutes_select = Mock()
            mock_chutes_select.ask.return_value = "chutes"
            
            # Set up side_effect for all questionary.select calls
            mock_questionary_select.side_effect = [
                mock_openai_select,         # First call for openai provider
                mock_quick_model_select,       # First call for quick model
                mock_deep_model_select,        # First call for deep model
                mock_chutes_select,          # Second call for chutes provider
                mock_chutes_quick_select,     # Second call for chutes quick model
                mock_chutes_deep_select       # Second call for chutes deep model
            ]
            
            mock_test_connection.return_value = True
            
            provider1 = select_provider()
            assert provider1 == "openai"
            
            # Switch to different provider (mock_chutes_select will be used)
            provider2 = select_provider()
            assert provider2 == "chutes"
            
            # Verify models are selected for new provider
            quick_model = select_model_for_provider(provider2, "quick_think")
            deep_model = select_model_for_provider(provider2, "deep_think")
            assert quick_model == "claude-3-haiku"
            assert deep_model == "claude-3-sonnet"
    
    def test_error_recovery_workflow(self):
        """Test workflow when errors occur during provider operations."""
        with patch('questionary.select') as mock_questionary_select, \
             patch('cli.llm_utils.get_llm_config') as mock_get_config, \
             patch('cli.llm_utils.test_provider_connection') as mock_test_connection:
            
            # Mock questionary.select for provider selection
            mock_provider_select = Mock()
            mock_provider_select.ask.return_value = "openai"
            mock_questionary_select.return_value = mock_provider_select
            
            # Mock config for connection test
            mock_config_instance = Mock()
            mock_provider_instance = Mock()
            mock_provider_instance.test_connection.return_value = False  # Connection failure
            mock_config_instance.get_provider_instance.return_value = mock_provider_instance
            mock_get_config.return_value = mock_config_instance
            
            mock_test_connection.return_value = False
            mock_get_models.return_value = {"openai": {"quick_think": [], "deep_think": []}}
            
            provider = select_provider()
            assert provider == "openai"
            
            # Connection test fails
            connection_ok = test_provider_connection(provider)
            assert connection_ok is False
            
            # Should still be able to get models (fallback)
            models = get_available_providers_and_models()
            assert "openai" in models


if __name__ == "__main__":
    pytest.main([__file__])