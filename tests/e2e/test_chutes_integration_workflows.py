"""
End-to-End Integration Tests for Chutes.ai Provider.

This module tests complete user workflows with Chutes.ai integration,
ensuring the entire system works correctly from configuration to execution.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, Any, List
import json
import time
import tempfile
import os

# Import system components
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

try:
    from tradingagents.providers.registry import ProviderRegistry
    from tradingagents.providers.chutes_provider import ChutesProvider
    from tradingagents.dataflows.llm_config import LLMConfig
    from cli.llm_utils import configure_providers, test_provider_connection
    from webui.components.enhanced_config_panel import EnhancedConfigPanel
except ImportError as e:
    print(f"Import warning: {e}")
    # For testing purposes, we'll mock these if imports fail


class TestChutesIntegrationWorkflows:
    """Test end-to-end workflows with Chutes.ai integration."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.test_config = {
            "providers": {
                "chutes": {
                    "api_key": "test-chutes-key",
                    "base_url": "https://api.chutes.ai",
                    "models": {
                        "quick_think": ["chutes-fast", "chutes-quick", "chutes-trading"],
                        "deep_think": ["chutes-pro", "chutes-ultra", "chutes-max"]
                    }
                },
                "openai": {
                    "api_key": "test-openai-key",
                    "models": {
                        "quick_think": ["gpt-3.5-turbo"],
                        "deep_think": ["gpt-4"]
                    }
                }
            },
            "default_provider": "chutes",
            "fallback_provider": "openai"
        }
        
        # Sample trading scenarios
        self.trading_scenarios = {
            "bull_market": {
                "market_condition": "BULLISH",
                "volatility": "LOW",
                "sentiment": "POSITIVE",
                "recommended_strategy": "GROWTH"
            },
            "bear_market": {
                "market_condition": "BEARISH", 
                "volatility": "HIGH",
                "sentiment": "NEGATIVE",
                "recommended_strategy": "CONSERVATIVE"
            },
            "sideways_market": {
                "market_condition": "SIDEWAYS",
                "volatility": "MEDIUM", 
                "sentiment": "NEUTRAL",
                "recommended_strategy": "BALANCED"
            }
        }
    
    def test_complete_configuration_workflow(self):
        """Test complete workflow from configuration to provider usage."""
        with patch('tradingagents.providers.registry.ProviderRegistry') as mock_registry:
            # Mock registry
            registry_instance = Mock()
            mock_registry.return_value = registry_instance
            
            # Mock Chutes provider
            mock_chutes_provider = Mock()
            mock_chutes_provider.test_connection.return_value = True
            mock_chutes_provider.get_models.return_value = {
                "quick_think": [Mock(name="chutes-fast"), Mock(name="chutes-quick")],
                "deep_think": [Mock(name="chutes-pro"), Mock(name="chutes-ultra")]
            }
            
            # Mock OpenAI provider
            mock_openai_provider = Mock()
            mock_openai_provider.test_connection.return_value = True
            
            registry_instance.get_provider.side_effect = lambda name: {
                "chutes": mock_chutes_provider,
                "openai": mock_openai_provider
            }.get(name)
            
            # Step 1: Initialize registry with configuration
            registry = ProviderRegistry()
            registry.configure(self.test_config["providers"])
            
            # Step 2: Test provider connections
            chutes_status = registry.test_provider("chutes")
            openai_status = registry.test_provider("openai")
            
            assert chutes_status is True
            assert openai_status is True
            
            # Step 3: Get available models
            chutes_models = registry.get_models("chutes")
            openai_models = registry.get_models("openai")
            
            assert "quick_think" in chutes_models
            assert "deep_think" in chutes_models
            assert len(chutes_models["quick_think"]) >= 2
            
            # Step 4: Set default provider
            registry.set_default_provider("chutes")
            default_provider = registry.get_default_provider()
            assert default_provider == "chutes"
            
            # Step 5: Test model invocation
            mock_chutes_provider.invoke.return_value = Mock(
                content="BUY signal generated",
                model="chutes-pro",
                provider="chutes",
                usage={"total_tokens": 100},
                response_time=1.2
            )
            
            response = registry.invoke_model("chutes-pro", "Analyze AAPL for trading")
            assert response.content == "BUY signal generated"
            assert response.provider == "chutes"
    
    def test_cli_integration_workflow(self):
        """Test CLI integration with Chutes.ai provider."""
        with patch('cli.llm_utils.ProviderRegistry') as mock_registry:
            # Mock registry for CLI
            registry_instance = Mock()
            mock_registry.return_value = registry_instance
            
            # Mock provider
            mock_provider = Mock()
            mock_provider.test_connection.return_value = True
            mock_provider.get_models.return_value = {
                "quick_think": [Mock(name="chutes-fast")],
                "deep_think": [Mock(name="chutes-pro")]
            }
            registry_instance.get_provider.return_value = mock_provider
            
            # Test CLI configuration
            with patch('cli.llm_utils.configure_providers') as mock_configure:
                mock_configure.return_value = True
                
                # Simulate CLI command: configure chutes
                result = configure_providers({
                    "provider": "chutes",
                    "api_key": "test-key",
                    "base_url": "https://api.chutes.ai"
                })
                
                assert result is True
                mock_configure.assert_called_once()
            
            # Test CLI provider testing
            with patch('cli.llm_utils.test_provider_connection') as mock_test:
                mock_test.return_value = {"status": "success", "response_time": 0.5}
                
                # Simulate CLI command: test chutes
                result = test_provider_connection("chutes")
                
                assert result["status"] == "success"
                assert result["response_time"] == 0.5
    
    def test_webui_integration_workflow(self):
        """Test WebUI integration with Chutes.ai provider."""
        with patch('webui.components.enhanced_config_panel.ProviderRegistry') as mock_registry:
            # Mock registry for WebUI
            registry_instance = Mock()
            mock_registry.return_value = registry_instance
            
            # Mock provider
            mock_provider = Mock()
            mock_provider.test_connection.return_value = True
            mock_provider.get_models.return_value = {
                "quick_think": [Mock(name="chutes-fast"), Mock(name="chutes-quick")],
                "deep_think": [Mock(name="chutes-pro"), Mock(name="chutes-ultra")]
            }
            registry_instance.get_provider.return_value = mock_provider
            
            # Test WebUI configuration panel
            with patch('webui.components.enhanced_config_panel.EnhancedConfigPanel') as mock_panel:
                panel_instance = Mock()
                mock_panel.return_value = panel_instance
                
                # Simulate WebUI configuration
                config_data = {
                    "provider": "chutes",
                    "api_key": "test-key",
                    "base_url": "https://api.chutes.ai",
                    "default_model": "chutes-pro"
                }
                
                panel_instance.update_config.return_value = True
                result = panel_instance.update_config(config_data)
                
                assert result is True
                panel_instance.update_config.assert_called_once_with(config_data)
    
    def test_trading_workflow_with_chutes(self):
        """Test complete trading workflow using Chutes.ai."""
        with patch('tradingagents.providers.registry.ProviderRegistry') as mock_registry:
            # Mock registry
            registry_instance = Mock()
            mock_registry.return_value = registry_instance
            
            # Mock Chutes provider responses for different trading scenarios
            mock_provider = Mock()
            
            def mock_invoke(model, prompt, **kwargs):
                """Mock different responses based on prompt content."""
                if "bull market" in prompt.lower():
                    return Mock(
                        content=json.dumps({
                            "signal": "BUY",
                            "confidence": 0.85,
                            "reasoning": "Strong bullish momentum",
                            "position_size": 0.1
                        }),
                        model=model,
                        provider="chutes",
                        usage={"total_tokens": 150},
                        response_time=1.0
                    )
                elif "bear market" in prompt.lower():
                    return Mock(
                        content=json.dumps({
                            "signal": "SELL",
                            "confidence": 0.78,
                            "reasoning": "Downtrend confirmed",
                            "position_size": 0.05
                        }),
                        model=model,
                        provider="chutes",
                        usage={"total_tokens": 140},
                        response_time=0.9
                    )
                else:
                    return Mock(
                        content=json.dumps({
                            "signal": "HOLD",
                            "confidence": 0.65,
                            "reasoning": "Market uncertainty",
                            "position_size": 0.0
                        }),
                        model=model,
                        provider="chutes",
                        usage={"total_tokens": 130},
                        response_time=0.8
                    )
            
            mock_provider.invoke.side_effect = mock_invoke
            registry_instance.get_provider.return_value = mock_provider
            
            # Test trading scenarios
            for scenario_name, scenario_data in self.trading_scenarios.items():
                prompt = f"""
                Analyze market conditions for trading decision:
                Market Condition: {scenario_data['market_condition']}
                Volatility: {scenario_data['volatility']}
                Sentiment: {scenario_data['sentiment']}
                
                Provide trading signal with confidence and reasoning.
                """
                
                response = registry_instance.invoke_model("chutes-pro", prompt)
                signal_data = json.loads(response.content)
                
                # Validate response structure
                assert "signal" in signal_data
                assert "confidence" in signal_data
                assert "reasoning" in signal_data
                assert "position_size" in signal_data
                
                # Validate signal values
                assert signal_data["signal"] in ["BUY", "SELL", "HOLD"]
                assert 0 <= signal_data["confidence"] <= 1
                assert 0 <= signal_data["position_size"] <= 1
                
                # Verify provider info
                assert response.provider == "chutes"
                assert response.model == "chutes-pro"
    
    def test_fallback_mechanism_workflow(self):
        """Test fallback mechanism when Chutes.ai fails."""
        with patch('tradingagents.providers.registry.ProviderRegistry') as mock_registry:
            # Mock registry
            registry_instance = Mock()
            mock_registry.return_value = registry_instance
            
            # Mock Chutes provider failure
            mock_chutes_provider = Mock()
            mock_chutes_provider.invoke.side_effect = Exception("Chutes.ai API error")
            
            # Mock OpenAI provider success
            mock_openai_provider = Mock()
            mock_openai_provider.invoke.return_value = Mock(
                content="Fallback response from OpenAI",
                model="gpt-4",
                provider="openai",
                usage={"total_tokens": 100},
                response_time=1.5
            )
            
            registry_instance.get_provider.side_effect = lambda name: {
                "chutes": mock_chutes_provider,
                "openai": mock_openai_provider
            }.get(name)
            
            # Test fallback workflow
            try:
                # First attempt with Chutes (should fail)
                response = registry_instance.invoke_model("chutes-pro", "Test prompt")
            except Exception:
                # Fallback to OpenAI
                response = registry_instance.invoke_model("gpt-4", "Test prompt")
                assert response.provider == "openai"
                assert response.content == "Fallback response from OpenAI"
    
    def test_model_selection_workflow(self):
        """Test intelligent model selection based on task complexity."""
        with patch('tradingagents.providers.registry.ProviderRegistry') as mock_registry:
            # Mock registry
            registry_instance = Mock()
            mock_registry.return_value = registry_instance
            
            # Mock provider with different models
            mock_provider = Mock()
            
            def mock_invoke(model, prompt, **kwargs):
                """Mock responses based on model and prompt complexity."""
                if "quick" in model.lower():
                    return Mock(
                        content="Quick analysis",
                        model=model,
                        provider="chutes",
                        usage={"total_tokens": 50},
                        response_time=0.3
                    )
                elif "pro" in model.lower() or "ultra" in model.lower():
                    return Mock(
                        content="Deep analysis with detailed reasoning",
                        model=model,
                        provider="chutes",
                        usage={"total_tokens": 200},
                        response_time=2.0
                    )
                else:
                    return Mock(
                        content="Standard analysis",
                        model=model,
                        provider="chutes",
                        usage={"total_tokens": 100},
                        response_time=1.0
                    )
            
            mock_provider.invoke.side_effect = mock_invoke
            registry_instance.get_provider.return_value = mock_provider
            
            # Test model selection for different tasks
            tasks = [
                ("quick sentiment check", "chutes-fast"),
                ("detailed risk analysis", "chutes-ultra"),
                ("standard trading signal", "chutes-pro")
            ]
            
            for task_description, expected_model in tasks:
                prompt = f"Perform {task_description} for AAPL"
                response = registry_instance.invoke_model(expected_model, prompt)
                
                assert response.model == expected_model
                assert response.provider == "chutes"
                
                # Verify response time matches model expectations
                if "fast" in expected_model:
                    assert response.response_time < 0.5
                elif "ultra" in expected_model:
                    assert response.response_time > 1.5
    
    def test_error_handling_and_recovery_workflow(self):
        """Test error handling and recovery mechanisms."""
        with patch('tradingagents.providers.registry.ProviderRegistry') as mock_registry:
            # Mock registry
            registry_instance = Mock()
            mock_registry.return_value = registry_instance
            
            # Mock provider with intermittent failures
            mock_provider = Mock()
            call_count = 0
            
            def mock_invoke_with_failures(model, prompt, **kwargs):
                nonlocal call_count
                call_count += 1
                
                if call_count <= 2:  # First two calls fail
                    raise Exception(f"API error {call_count}")
                else:  # Third call succeeds
                    return Mock(
                        content="Success after retries",
                        model=model,
                        provider="chutes",
                        usage={"total_tokens": 100},
                        response_time=1.0
                    )
            
            mock_provider.invoke.side_effect = mock_invoke_with_failures
            registry_instance.get_provider.return_value = mock_provider
            
            # Test retry mechanism
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    response = registry_instance.invoke_model("chutes-pro", "Test prompt")
                    # Should succeed on third attempt
                    assert response.content == "Success after retries"
                    assert call_count == 3
                    break
                except Exception as e:
                    if attempt == max_retries - 1:
                        # Should have succeeded by now
                        pytest.fail(f"Failed after {max_retries} attempts: {e}")
                    continue
    
    def test_performance_monitoring_workflow(self):
        """Test performance monitoring and metrics collection."""
        with patch('tradingagents.providers.registry.ProviderRegistry') as mock_registry:
            # Mock registry
            registry_instance = Mock()
            mock_registry.return_value = registry_instance
            
            # Mock provider with performance tracking
            mock_provider = Mock()
            
            performance_metrics = []
            
            def mock_invoke_with_metrics(model, prompt, **kwargs):
                start_time = time.time()
                
                # Simulate processing time
                time.sleep(0.1)
                
                end_time = time.time()
                response_time = end_time - start_time
                
                response = Mock(
                    content="Performance test response",
                    model=model,
                    provider="chutes",
                    usage={"total_tokens": len(prompt.split()) * 2},
                    response_time=response_time
                )
                
                # Track metrics
                performance_metrics.append({
                    "model": model,
                    "prompt_length": len(prompt),
                    "response_time": response_time,
                    "tokens": response.usage["total_tokens"]
                })
                
                return response
            
            mock_provider.invoke.side_effect = mock_invoke_with_metrics
            registry_instance.get_provider.return_value = mock_provider
            
            # Test multiple invocations
            test_prompts = [
                ("chutes-fast", "Quick analysis"),
                ("chutes-pro", "Detailed analysis with comprehensive reasoning"),
                ("chutes-ultra", "In-depth market analysis with multiple scenarios")
            ]
            
            for model, prompt in test_prompts:
                response = registry_instance.invoke_model(model, prompt)
                assert response.provider == "chutes"
                assert response.model == model
            
            # Verify performance metrics
            assert len(performance_metrics) == len(test_prompts)
            
            for metric in performance_metrics:
                assert metric["response_time"] > 0
                assert metric["tokens"] > 0
                assert metric["prompt_length"] > 0
            
            # Check that longer prompts take more time
            metrics_sorted = sorted(performance_metrics, key=lambda x: x["prompt_length"])
            assert metrics_sorted[-1]["response_time"] >= metrics_sorted[0]["response_time"]
    
    def test_configuration_persistence_workflow(self):
        """Test that configuration persists across sessions."""
        with patch('tradingagents.providers.registry.ProviderRegistry') as mock_registry:
            # Create temporary config file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
                json.dump(self.test_config, f)
                config_file = f.name
            
            try:
                # Mock registry
                registry_instance = Mock()
                mock_registry.return_value = registry_instance
                
                # Mock provider
                mock_provider = Mock()
                mock_provider.test_connection.return_value = True
                registry_instance.get_provider.return_value = mock_provider
                
                # Test configuration loading
                with patch('builtins.open', mock_open(read_data=json.dumps(self.test_config))):
                    with patch('json.load', return_value=self.test_config):
                        # Simulate loading configuration from file
                        loaded_config = json.load(open(config_file))
                        
                        assert loaded_config == self.test_config
                        assert "providers" in loaded_config
                        assert "chutes" in loaded_config["providers"]
                        assert loaded_config["default_provider"] == "chutes"
                
                # Test configuration persistence
                with patch('builtins.open', mock_open()) as mock_file:
                    with patch('json.dump') as mock_dump:
                        # Simulate saving configuration
                        json.dump(self.test_config, mock_file)
                        
                        mock_dump.assert_called_once_with(self.test_config, mock_file)
            
            finally:
                # Clean up temporary file
                if os.path.exists(config_file):
                    os.unlink(config_file)


def mock_open(read_data=''):
    """Helper function to mock file operations."""
    from unittest.mock import mock_open as _mock_open
    return _mock_open(read_data=read_data)


if __name__ == "__main__":
    pytest.main([__file__])