#!/usr/bin/env python3
"""
Simple validation script for Chutes.ai integration.

This script tests basic connectivity and functionality of the Chutes.ai provider
in the modern LLM provider abstraction layer.

Usage:
    python scripts/test_chutes_simple.py

Requirements:
    - CHUTES_API_KEY environment variable set
    - chutes_provider.py properly configured
"""

import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from tradingagents.llm_providers.get_llm import get_llm
from tradingagents.llm_providers.base import LLMProvider


def test_chutes_connectivity():
    """Test basic Chutes.ai connectivity and invocation."""
    print("=" * 70)
    print("CHUTES.AI INTEGRATION TEST SCRIPT")
    print("=" * 70)
    print()
    
    # Step 1: Check environment
    print("Step 1: Checking environment...")
    print("-" * 70)
    
    api_key = os.getenv("CHUTES_API_KEY", "").strip()
    if not api_key:
        print("❌ CHUTES_API_KEY not set in environment")
        print("   Please set: export CHUTES_API_KEY='your_key_here'")
        return False
    
    print(f"✅ CHUTES_API_KEY found (length: {len(api_key)} chars)")
    print()
    
    # Step 2: Create LLM instance
    print("Step 2: Creating Chutes.ai LLM instance...")
    print("-" * 70)
    
    try:
        # Using the modern get_llm() factory function
        llm = get_llm("chutes:deepseek-ai/DeepSeek-V3.1-turbo")
        print(f"✅ LLM instance created successfully")
        print(f"   Provider: {type(llm).__name__}")
        print(f"   Model: deepseek-ai/DeepSeek-V3.1-turbo")
        print()
    except Exception as e:
        print(f"❌ Failed to create LLM instance: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Step 3: Test basic invocation
    print("Step 3: Testing basic invocation...")
    print("-" * 70)
    
    test_message = "Say 'Chutes.ai integration successful!' in a single short sentence."
    
    try:
        print(f"Sending test message: '{test_message}'")
        print()
        
        response = llm.invoke(test_message)
        
        print(f"✅ Received response from Chutes.ai")
        print(f"   Response: {response}")
        print()
        
    except Exception as e:
        print(f"❌ Failed to invoke LLM: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Step 4: Validate response type
    print("Step 4: Validating response...")
    print("-" * 70)
    
    if isinstance(response, str):
        print(f"✅ Response is a valid string ({len(response)} chars)")
        if len(response) > 0:
            print(f"✅ Response is non-empty")
        else:
            print(f"⚠️  Response is empty")
            return False
    else:
        print(f"❌ Response is not a string: {type(response)}")
        return False
    
    print()
    
    # Final summary
    print("=" * 70)
    print("✅ ALL TESTS PASSED - CHUTES.AI INTEGRATION IS WORKING")
    print("=" * 70)
    print()
    print("Next steps:")
    print("1. Run integration tests: pytest tests/integration/test_chutes_provider.py")
    print("2. Configure default provider in .env or config/llm_providers.yaml")
    print("3. Update TradingAgentsGraph to use get_llm() factory")
    print()
    
    return True


def test_provider_listing():
    """Test that both providers are properly configured."""
    print("Bonus: Listing available providers...")
    print("-" * 70)
    
    try:
        # Test OpenAI provider
        print("Testing OpenAI provider creation...")
        openai_llm = get_llm("gpt-4o-mini")
        print(f"✅ OpenAI provider available")
        
        # Test Chutes provider
        print("Testing Chutes provider creation...")
        chutes_llm = get_llm("chutes:deepseek-ai/DeepSeek-V3.1-turbo")
        print(f"✅ Chutes provider available")
        
        print()
        return True
    except Exception as e:
        print(f"⚠️  Error testing providers: {e}")
        return False


if __name__ == "__main__":
    try:
        success = test_chutes_connectivity()
        
        # Run bonus test
        print()
        test_provider_listing()
        
        # Exit with appropriate code
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        print("\n\n❌ Test interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
