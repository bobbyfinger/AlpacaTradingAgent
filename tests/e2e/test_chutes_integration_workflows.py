"""
End-to-End Integration Tests for Chutes.ai Provider.

This module tests complete user workflows with Chutes.ai integration,
ensuring the entire system works correctly from configuration to execution.
"""

import pytest
import os
import sys
from typing import Dict, Any

# Setup path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

# Set test API key
os.environ['OPENAI_API_KEY'] = 'sk-test-for-e2e-testing-only'


class TestChutesIntegrationWorkflows:
    """Test end-to-end workflows with Chutes.ai integration using real providers."""
    
    def test_configuration_loading(self):
        """Test that configuration loads correctly from YAML."""
        import yaml
        
        config_path = "config/llm_providers.yaml"
        assert os.path.exists(config_path), "Configuration file not found"
        
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        # Validate configuration structure
        assert 'default_provider' in config
        assert config['default_provider'] == 'openai', "Default provider should be OpenAI"
        assert 'providers' in config
        assert 'openai' in config['providers']
        assert 'chutes' in config['providers']
        assert 'fallback_providers' in config
        assert 'openai' in config['fallback_providers']
    
    def test_provider_registry_initialization(self):
        """Test that provider registry initializes and registers both providers."""
        from tradingagents.providers.registry import ProviderRegistry
        
        # Get list of registered providers
        providers = ProviderRegistry.list_providers()
        
        assert 'openai' in providers, "OpenAI provider should be registered"
        assert 'chutes' in providers, "Chutes provider should be registered"
        
        # Verify provider classes can be retrieved
        openai_class = ProviderRegistry.get_provider_class('openai')
        chutes_class = ProviderRegistry.get_provider_class('chutes')
        
        assert openai_class is not None
        assert chutes_class is not None
        assert openai_class.__name__ == 'OpenAIProvider'
        assert chutes_class.__name__ == 'ChutesProvider'
    
    def test_llm_configuration_module(self):
        """Test that LLM configuration module loads models correctly."""
        from tradingagents.dataflows.llm_config import LLMConfig
        
        config = LLMConfig()
        
        # Test OpenAI models
        openai_models = config.get_available_models('openai')
        assert 'quick_think' in openai_models
        assert 'deep_think' in openai_models
        assert len(openai_models['quick_think']) > 0
        assert len(openai_models['deep_think']) > 0
        
        # Test Chutes models
        chutes_models = config.get_available_models('chutes')
        assert 'quick_think' in chutes_models
        assert 'deep_think' in chutes_models
        assert len(chutes_models['quick_think']) > 0
        assert len(chutes_models['deep_think']) > 0
    
    def test_trading_graph_initialization_default(self):
        """Test TradingAgentsGraph initializes with default OpenAI configuration."""
        from tradingagents.graph.trading_graph import TradingAgentsGraph
        
        # Create graph with default configuration
        graph = TradingAgentsGraph()
        
        # Verify graph initialized
        assert graph is not None
        assert graph.quick_thinking_llm is not None
        assert graph.deep_thinking_llm is not None
        
        # Verify LLMs are ChatOpenAI (default)
        from langchain_openai import ChatOpenAI
        assert isinstance(graph.quick_thinking_llm, ChatOpenAI)
        assert isinstance(graph.deep_thinking_llm, ChatOpenAI)
        
        # Verify graph components
        assert graph.conditional_logic is not None
        assert graph.graph_setup is not None
        assert len(graph.tool_nodes) > 0
        assert graph.graph is not None
    
    def test_trading_graph_with_custom_models(self):
        """Test TradingAgentsGraph with custom model configuration."""
        from tradingagents.graph.trading_graph import TradingAgentsGraph
        from tradingagents.default_config import DEFAULT_CONFIG
        
        # Create custom config
        custom_config = DEFAULT_CONFIG.copy()
        custom_config['quick_think_llm'] = 'openai:gpt-4o'
        custom_config['deep_think_llm'] = 'openai:o3'
        
        # Create graph with custom config
        graph = TradingAgentsGraph(config=custom_config)
        
        # Verify graph initialized
        assert graph is not None
        assert graph.quick_thinking_llm is not None
        assert graph.deep_thinking_llm is not None
    
    def test_chutes_fallback_without_api_key(self):
        """Test Chutes fallback mechanism when CHUTES_API_KEY is not set."""
        from tradingagents.graph.trading_graph import TradingAgentsGraph
        
        # Ensure CHUTES_API_KEY is not set
        if 'CHUTES_API_KEY' in os.environ:
            del os.environ['CHUTES_API_KEY']
        
        # Create graph
        graph = TradingAgentsGraph()
        
        # Test _create_llm with Chutes model (should fallback to OpenAI)
        chutes_llm = graph._create_llm('chutes:zai-org/GLM-4.5-Air', os.environ['OPENAI_API_KEY'])
        
        # Should return ChutesWithFallback wrapper
        assert chutes_llm is not None
        assert hasattr(chutes_llm, 'invoke'), "LLM should have invoke method"
        assert hasattr(chutes_llm, 'bind_tools'), "LLM should have bind_tools method"
    
    def test_chutes_fallback_wrapper_structure(self):
        """Test that ChutesWithFallback wrapper is properly structured (with API key)."""
        from tradingagents.graph.trading_graph import TradingAgentsGraph
        
        # Set a dummy Chutes API key to trigger wrapper creation
        os.environ['CHUTES_API_KEY'] = 'sk-test-chutes-key-only'
        
        try:
            graph = TradingAgentsGraph()
            chutes_llm = graph._create_llm('chutes:zai-org/GLM-4.5-Air', os.environ['OPENAI_API_KEY'])
            
            # With API key set, should attempt to create wrapper
            # The wrapper will be created but may still use OpenAI for invoke if model not found
            assert hasattr(chutes_llm, 'invoke'), "LLM should have invoke method"
            assert hasattr(chutes_llm, 'bind_tools'), "LLM should have bind_tools method"
            
            # If it's a wrapper, verify structure
            if hasattr(chutes_llm, 'chutes_llm'):
                assert hasattr(chutes_llm, 'openai_llm'), "Wrapper should have openai_llm"
                assert hasattr(chutes_llm, '_use_openai'), "Wrapper should track fallback state"
                assert chutes_llm.chutes_llm is not None
                assert chutes_llm.openai_llm is not None
        finally:
            # Clean up
            if 'CHUTES_API_KEY' in os.environ:
                del os.environ['CHUTES_API_KEY']
    
    def test_openai_direct_model(self):
        """Test OpenAI model creation without fallback wrapper."""
        from tradingagents.graph.trading_graph import TradingAgentsGraph
        from langchain_openai import ChatOpenAI
        
        graph = TradingAgentsGraph()
        
        # Create OpenAI model directly (should not use fallback wrapper)
        openai_llm = graph._create_llm('openai:gpt-4o-mini', os.environ['OPENAI_API_KEY'])
        
        # Should be ChatOpenAI, not wrapper
        assert isinstance(openai_llm, ChatOpenAI)
        assert not hasattr(openai_llm, 'chutes_llm'), "Direct OpenAI should not have wrapper"
    
    def test_cli_provider_selection_functions(self):
        """Test CLI provider selection functions."""
        from cli.llm_utils import (
            get_available_providers_and_models,
            select_provider,
            select_model_for_provider
        )
        
        # Test provider discovery
        providers_models = get_available_providers_and_models()
        assert 'openai' in providers_models
        assert 'chutes' in providers_models
        
        # Test model discovery per provider
        assert 'quick_think' in providers_models['openai']
        assert 'deep_think' in providers_models['openai']
        assert 'quick_think' in providers_models['chutes']
        assert 'deep_think' in providers_models['chutes']
        
        # Verify models exist
        assert len(providers_models['openai']['quick_think']) > 0
        assert len(providers_models['openai']['deep_think']) > 0
        assert len(providers_models['chutes']['quick_think']) > 0
    
    def test_llm_config_model_selection(self):
        """Test LLM configuration model selection."""
        from tradingagents.dataflows.llm_config import LLMConfig
        import yaml
        
        # Load configuration directly from YAML
        with open('config/llm_providers.yaml') as f:
            config_data = yaml.safe_load(f)
        
        # Test OpenAI models from config
        openai_models = config_data['providers']['openai']['models']
        assert 'quick_think' in openai_models
        assert 'deep_think' in openai_models
        assert 'gpt-4o-mini' in openai_models['quick_think']
        assert 'o3-mini' in openai_models['deep_think']
        
        # Test Chutes models from config
        chutes_models = config_data['providers']['chutes']['models']
        assert 'quick_think' in chutes_models
        assert 'deep_think' in chutes_models
        assert 'zai-org/GLM-4.5-Air' in chutes_models['quick_think'] or \
               'meituan-longcat/LongCat-Flash-Chat-FP8' in chutes_models['quick_think']
    
    def test_default_config_values(self):
        """Test default configuration values."""
        from tradingagents.default_config import DEFAULT_CONFIG
        
        # Verify default LLM settings
        assert 'quick_think_llm' in DEFAULT_CONFIG
        assert 'deep_think_llm' in DEFAULT_CONFIG
        
        # Default should be OpenAI models
        quick_model = DEFAULT_CONFIG['quick_think_llm']
        deep_model = DEFAULT_CONFIG['deep_think_llm']
        
        assert quick_model == 'gpt-4o-mini'
        assert deep_model == 'o3-mini'
    
    def test_provider_registry_provider_info(self):
        """Test getting provider information from registry."""
        from tradingagents.providers.registry import ProviderRegistry
        
        # Get OpenAI provider info
        openai_info = ProviderRegistry.get_provider_info('openai')
        assert openai_info['name'] == 'openai'
        assert 'models' in openai_info
        assert openai_info['supports_streaming'] is True
        assert openai_info['supports_embeddings'] is True
        
        # Get Chutes provider info
        chutes_info = ProviderRegistry.get_provider_info('chutes')
        assert chutes_info['name'] == 'chutes'
        assert 'models' in chutes_info
    
    def test_provider_caching_mechanism(self):
        """Test provider instance caching."""
        from tradingagents.providers.registry import ProviderRegistry
        
        config = {'api_key': 'test-key'}
        
        # Create first instance
        instance1 = ProviderRegistry.get_provider_instance('openai', config)
        
        # Create second instance with same config (should be cached)
        instance2 = ProviderRegistry.get_provider_instance('openai', config)
        
        # Should be same instance due to caching
        assert instance1 is instance2
        
        # Clear cache
        ProviderRegistry.clear_cache()
        
        # New instance should be created after cache clear
        instance3 = ProviderRegistry.get_provider_instance('openai', config)
        assert instance3 is not instance1
    
    def test_configuration_supports_env_variables(self):
        """Test that configuration supports environment variables."""
        import yaml
        
        config_path = "config/llm_providers.yaml"
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        # Check that API keys use environment variable format
        openai_key = config['providers']['openai'].get('api_key')
        chutes_key = config['providers']['chutes'].get('api_key')
        
        assert '${' in openai_key or 'OPENAI' in openai_key
        assert '${' in chutes_key or 'CHUTES' in chutes_key
    
    def test_fallback_providers_configuration(self):
        """Test fallback providers configuration."""
        import yaml
        
        config_path = "config/llm_providers.yaml"
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        # Verify fallback configuration
        assert 'fallback_providers' in config
        assert isinstance(config['fallback_providers'], list)
        assert len(config['fallback_providers']) > 0
        assert 'openai' in config['fallback_providers']
    
    def test_graph_with_all_analysts(self):
        """Test TradingAgentsGraph with all analyst types."""
        from tradingagents.graph.trading_graph import TradingAgentsGraph
        
        selected_analysts = ["market", "social", "news", "fundamentals", "macro"]
        
        graph = TradingAgentsGraph(selected_analysts=selected_analysts)
        
        # Verify graph initialized
        assert graph is not None
        assert graph.graph is not None
        
        # Verify all analyst tool nodes exist
        assert 'market' in graph.tool_nodes
        assert 'social' in graph.tool_nodes
        assert 'news' in graph.tool_nodes
    
    def test_graph_memory_initialization(self):
        """Test that graph memory systems initialize correctly."""
        from tradingagents.graph.trading_graph import TradingAgentsGraph
        
        graph = TradingAgentsGraph()
        
        # Verify memory systems initialized
        assert graph.bull_memory is not None
        assert graph.bear_memory is not None
        assert graph.trader_memory is not None
        assert graph.invest_judge_memory is not None
        assert graph.risk_manager_memory is not None
    
    def test_rapid_provider_switching(self):
        """Test rapid provider switching without errors."""
        from tradingagents.providers.registry import ProviderRegistry
        from tradingagents.graph.trading_graph import TradingAgentsGraph
        
        graph = TradingAgentsGraph()
        api_key = os.environ['OPENAI_API_KEY']
        
        # Rapidly switch between providers
        for _ in range(3):
            openai_llm = graph._create_llm('openai:gpt-4o', api_key)
            chutes_llm = graph._create_llm('chutes:zai-org/GLM-4.5-Air', api_key)
            
            assert openai_llm is not None
            assert chutes_llm is not None
    
    def test_configuration_persistence(self):
        """Test that configuration persists across multiple reads."""
        import yaml
        
        config_path = "config/llm_providers.yaml"
        
        # Read configuration multiple times
        configs = []
        for _ in range(3):
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            configs.append(config)
        
        # All reads should be identical
        for config in configs[1:]:
            assert config['default_provider'] == configs[0]['default_provider']
            assert config['providers'].keys() == configs[0]['providers'].keys()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
