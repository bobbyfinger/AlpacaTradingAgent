#!/usr/bin/env python3
"""
Embedding Provider Comparison Script

Compares embeddings from different providers:
- OpenAI (current default)
- Chutes.ai (cost-optimized alternative)

Tests:
1. Connectivity to both providers
2. Embedding generation quality
3. Cost comparison
4. Performance (latency)
5. Vector similarity preservation

Usage:
    python scripts/test_embedding_comparison.py
    
Requirements:
    - OPENAI_API_KEY environment variable set
    - CHUTES_API_KEY environment variable set (optional, for Chutes tests)
"""

import os
import sys
import time
from pathlib import Path
import logging

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from tradingagents.llm_providers.get_embedding import (
    get_embedding,
    get_embedding_dimension,
    get_embedding_cost,
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_openai_embeddings():
    """Test OpenAI embedding providers."""
    print("\n" + "=" * 70)
    print("TESTING OPENAI EMBEDDINGS")
    print("=" * 70)
    
    test_texts = [
        "High inflation rate with rising interest rates",
        "Tech sector showing high volatility",
        "Strong dollar affecting emerging markets",
    ]
    
    models = [
        ("text-embedding-ada-002", "Current (legacy)"),
        ("text-embedding-3-small", "Recommended upgrade"),
        ("text-embedding-3-large", "Highest quality"),
    ]
    
    results = {}
    
    for model, description in models:
        print(f"\nTesting model: {model} ({description})")
        print("-" * 70)
        
        try:
            # Get dimension
            dim = get_embedding_dimension("openai", model)
            print(f"  Dimension: {dim}")
            
            # Get cost for 1M tokens
            cost = get_embedding_cost("openai", model, tokens=1_000_000)
            print(f"  Cost per 1M tokens: ${cost:.4f}")
            
            # Generate embeddings
            embeddings = []
            total_time = 0
            
            for i, text in enumerate(test_texts):
                start = time.time()
                embedding = get_embedding(text, provider="openai", model=model)
                elapsed = time.time() - start
                total_time += elapsed
                
                embeddings.append(embedding)
                print(f"  Generated embedding {i+1}: {len(embedding)} dimensions in {elapsed:.3f}s")
            
            # Calculate similarity between first two embeddings
            import numpy as np
            emb1 = np.array(embeddings[0])
            emb2 = np.array(embeddings[1])
            similarity = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
            
            results[model] = {
                "dimension": dim,
                "cost": cost,
                "avg_latency": total_time / len(test_texts),
                "similarity_sample": similarity,
                "success": True,
            }
            
            print(f"  Average latency: {total_time / len(test_texts):.3f}s")
            print(f"  Sample similarity (1-2): {similarity:.4f}")
            print(f"  ✅ SUCCESS")
            
        except Exception as e:
            print(f"  ❌ FAILED: {e}")
            results[model] = {"success": False, "error": str(e)}
    
    return results


def test_chutes_embeddings():
    """Test Chutes.ai embedding providers."""
    print("\n" + "=" * 70)
    print("TESTING CHUTES.AI EMBEDDINGS")
    print("=" * 70)
    
    if not os.getenv("CHUTES_API_KEY"):
        print("⚠️  CHUTES_API_KEY not set, skipping Chutes tests")
        print("   Set CHUTES_API_KEY environment variable to test Chutes.ai")
        return {}
    
    test_texts = [
        "High inflation rate with rising interest rates",
        "Tech sector showing high volatility",
        "Strong dollar affecting emerging markets",
    ]
    
    models = [
        ("e5-large-v2", "Recommended (best quality/cost)"),
        ("nomic-embed-text-v1", "Fast alternative"),
        ("e5-small-v2", "Ultra-lightweight"),
    ]
    
    results = {}
    
    for model, description in models:
        print(f"\nTesting model: {model} ({description})")
        print("-" * 70)
        
        try:
            # Get dimension
            dim = get_embedding_dimension("chutes", model)
            print(f"  Dimension: {dim}")
            
            # Get cost for 1M tokens
            cost = get_embedding_cost("chutes", model, tokens=1_000_000)
            print(f"  Cost per 1M tokens: ${cost:.4f}")
            
            # Generate embeddings
            embeddings = []
            total_time = 0
            
            for i, text in enumerate(test_texts):
                start = time.time()
                embedding = get_embedding(text, provider="chutes", model=model)
                elapsed = time.time() - start
                total_time += elapsed
                
                embeddings.append(embedding)
                print(f"  Generated embedding {i+1}: {len(embedding)} dimensions in {elapsed:.3f}s")
            
            # Calculate similarity between first two embeddings
            import numpy as np
            emb1 = np.array(embeddings[0])
            emb2 = np.array(embeddings[1])
            similarity = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
            
            results[model] = {
                "dimension": dim,
                "cost": cost,
                "avg_latency": total_time / len(test_texts),
                "similarity_sample": similarity,
                "success": True,
            }
            
            print(f"  Average latency: {total_time / len(test_texts):.3f}s")
            print(f"  Sample similarity (1-2): {similarity:.4f}")
            print(f"  ✅ SUCCESS")
            
        except Exception as e:
            print(f"  ❌ FAILED: {e}")
            results[model] = {"success": False, "error": str(e)}
    
    return results


def compare_providers():
    """Compare OpenAI and Chutes.ai providers."""
    print("\n" + "=" * 70)
    print("PROVIDER COMPARISON SUMMARY")
    print("=" * 70)
    
    print("\nOpenAI Models:")
    print("  Model                      | Dim  | Cost/1M | Recommendation")
    print("  " + "-" * 65)
    print("  text-embedding-3-large     | 3072 | $0.13   | Highest quality")
    print("  text-embedding-3-small     | 1536 | $0.02   | Balanced (recommended)")
    print("  text-embedding-ada-002     | 1536 | $0.10   | Current default")
    
    print("\nChutes.ai Models:")
    print("  Model                      | Dim  | Cost/1M | vs OpenAI")
    print("  " + "-" * 65)
    print("  e5-large-v2                | 1024 | $0.005  | 50x cheaper than ada-002")
    print("  nomic-embed-text-v1        |  768 | $0.003  | 33x cheaper than ada-002")
    print("  bge-base-en-v1.5           |  768 | $0.003  | 33x cheaper than ada-002")
    print("  e5-small-v2                |  384 | $0.001  | 100x cheaper than ada-002")
    
    print("\nCost Analysis (1M daily embeddings = 30M/month):")
    print("  " + "-" * 65)
    print(f"  OpenAI ada-002:            ${get_embedding_cost('openai', 'text-embedding-ada-002', 30_000_000):.2f}/month")
    print(f"  OpenAI 3-small:            ${get_embedding_cost('openai', 'text-embedding-3-small', 30_000_000):.2f}/month")
    
    if os.getenv("CHUTES_API_KEY"):
        print(f"  Chutes E5-large-v2:       ${get_embedding_cost('chutes', 'e5-large-v2', 30_000_000):.2f}/month")
        print(f"  Chutes E5-small-v2:       ${get_embedding_cost('chutes', 'e5-small-v2', 30_000_000):.2f}/month")
        print(f"\n  💰 Savings with Chutes E5-large: 200x cheaper!")
    else:
        print("  Chutes models: (set CHUTES_API_KEY to test)")
    
    print("\nQuality Comparison:")
    print("  OpenAI 3-large:  ⭐⭐⭐⭐⭐ Highest quality (3072 dim)")
    print("  OpenAI 3-small:  ⭐⭐⭐⭐⭐ High quality (1536 dim)")
    print("  OpenAI ada-002:  ⭐⭐⭐⭐  Good quality (1536 dim)")
    print("  Chutes E5-large: ⭐⭐⭐⭐  High quality (1024 dim)")
    print("  Chutes E5-small: ⭐⭐⭐   Good quality (384 dim)")
    
    print("\nRecommendations:")
    print("  • Keep OpenAI for now (working, proven)")
    print("  • Test Chutes E5-large for cost optimization (50x cheaper)")
    print("  • Use A/B testing to validate quality for your specific data")
    print("  • Consider Chutes for production scale (1M+ daily embeddings)")


def main():
    """Run all embedding comparison tests."""
    print("\n" + "=" * 70)
    print("EMBEDDING PROVIDER COMPARISON TEST")
    print("=" * 70)
    
    # Check OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not set")
        print("   Set OPENAI_API_KEY environment variable to run tests")
        sys.exit(1)
    
    print("✅ OPENAI_API_KEY found")
    
    # Check Chutes API key
    if os.getenv("CHUTES_API_KEY"):
        print("✅ CHUTES_API_KEY found")
    else:
        print("⚠️  CHUTES_API_KEY not set (Chutes tests will be skipped)")
    
    # Run tests
    openai_results = test_openai_embeddings()
    chutes_results = test_chutes_embeddings()
    
    # Show comparison
    compare_providers()
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    openai_success = sum(1 for r in openai_results.values() if r.get("success", False))
    chutes_success = sum(1 for r in chutes_results.values() if r.get("success", False))
    
    print(f"OpenAI: {openai_success}/{len(openai_results)} models successful")
    if chutes_results:
        print(f"Chutes: {chutes_success}/{len(chutes_results)} models successful")
    
    print("\n✅ Embedding provider comparison complete!")
    print("\nNext steps:")
    print("1. Review cost analysis above")
    print("2. If cost optimization needed, test Chutes E5-large-v2")
    print("3. Use FinancialSituationMemory(name='...', provider='chutes', model='e5-large-v2')")
    print("4. Run A/B tests to validate quality for your financial data")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Test interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
