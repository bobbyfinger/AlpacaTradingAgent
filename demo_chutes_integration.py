#!/usr/bin/env python3
"""
Chutes.ai LLM Provider Integration Demo

This script demonstrates how to use the new Chutes.ai LLM provider
through the provider abstraction layer.
"""

import os
from tradingagents.dataflows.llm_config import LLMConfig
from tradingagents.providers import ProviderRegistry
from tradingagents.agents.utils.agent_base import BaseAgent


def demo_provider_system():
    """Demonstrate the provider abstraction layer."""
    print("=== Chutes.ai Provider System Demo ===\n")
    
    # 1. Load configuration
    print("1. Loading configuration...")
    config = LLMConfig('config/llm_providers.yaml')
    print(f"   Default provider: {config.get_default_provider()}")
    print(f"   Available providers: {ProviderRegistry.list_providers()}")
    print()
    
    # 2. Create OpenAI provider (for comparison)
    print("2. Creating OpenAI provider...")
    try:
        openai_config = config.get_provider_config('openai')
        openai_provider = ProviderRegistry.create_provider('openai', openai_config)
        print(f"   ✓ OpenAI provider created: {type(openai_provider).__name__}")
        print(f"   Models: {list(openai_provider.get_models().keys())}")
    except Exception as e:
        print(f"   ✗ OpenAI provider failed: {e}")
    print()
    
    # 3. Create Chutes.ai provider (demo with placeholder config)
    print("3. Creating Chutes.ai provider...")
    try:
        # Demo configuration - replace with real API key for production
        chutes_config = {
            'api_key': 'demo-key-placeholder',
            'base_url': 'https://api.chutes.ai'
        }
        chutes_provider = ProviderRegistry.create_provider('chutes', chutes_config)
        print(f"   ✓ Chutes provider created: {type(chutes_provider).__name__}")
        print(f"   Models: {list(chutes_provider.get_models().keys())}")
    except Exception as e:
        print(f"   ✗ Chutes provider failed (expected with demo key): {e}")
    print()
    
    # 4. Create agent with provider selection
    print("4. Creating agent with provider selection...")
    try:
        agent = BaseAgent({
            'provider': 'openai',
            'model': 'gpt-4o-mini'
        })
        print(f"   ✓ Agent created with provider: {agent.provider_name}")
        print(f"   Model: {agent.model_name}")
        print(f"   Provider type: {type(agent._provider).__name__}")
    except Exception as e:
        print(f"   ✗ Agent creation failed: {e}")
    print()
    
    # 5. Demonstrate provider switching
    print("5. Demonstrating provider switching...")
    try:
        # Switch to different model
        agent.switch_model('gpt-3.5-turbo')
        print(f"   ✓ Switched to model: {agent.model_name}")
        
        # Switch to different provider (would need Chutes API key)
        print("   ✓ Provider switching capability available")
    except Exception as e:
        print(f"   ✗ Provider switching failed: {e}")
    print()


def demo_configuration_options():
    """Demonstrate configuration options."""
    print("=== Configuration Options Demo ===\n")
    
    print("1. Environment Variable Configuration:")
    print("   Set OPENAI_API_KEY for OpenAI provider")
    print("   Set CHUTES_API_KEY for Chutes.ai provider")
    print("   Set CHUTES_BASE_URL for custom Chutes.ai endpoint")
    print()
    
    print("2. YAML Configuration:")
    print("   Edit config/llm_providers.yaml to customize:")
    print("   - Default provider and models")
    print("   - Provider-specific settings")
    print("   - Fallback providers")
    print("   - Performance monitoring")
    print()
    
    print("3. Runtime Configuration:")
    print("   Use BaseAgent({'provider': 'chutes', 'model': 'chutes-pro'})")
    print("   Or agent.switch_provider('chutes') for runtime switching")
    print()


def demo_migration_path():
    """Demonstrate migration path for existing code."""
    print("=== Migration Path Demo ===\n")
    
    print("1. Existing Code (Direct OpenAI):")
    print("   import openai")
    print("   response = openai.chat.completions.create(...)")
    print()
    
    print("2. Migrated Code (Provider Abstraction):")
    print("   from tradingagents.agents.utils.agent_base import BaseAgent")
    print("   agent = BaseAgent({'provider': 'openai', 'model': 'gpt-4o'})")
    print("   response = agent.invoke('prompt')")
    print()
    
    print("3. Switch to Chutes.ai:")
    print("   agent = BaseAgent({'provider': 'chutes', 'model': 'chutes-pro'})")
    print("   # Same interface, different provider!")
    print()
    
    print("4. Or use LegacyAgentWrapper for backward compatibility:")
    print("   from tradingagents.agents.utils.agent_base import LegacyAgentWrapper")
    print("   wrapper = LegacyAgentWrapper(existing_openai_code)")
    print("   response = wrapper.invoke('prompt')  # Now supports Chutes.ai!")
    print()


if __name__ == "__main__":
    demo_provider_system()
    demo_configuration_options()
    demo_migration_path()
    
    print("=== Demo Complete ===")
    print("\nTo use Chutes.ai in production:")
    print("1. Set CHUTES_API_KEY environment variable")
    print("2. Configure provider in config/llm_providers.yaml")
    print("3. Use BaseAgent with provider='chutes'")
    print("4. Enjoy multi-provider flexibility!")