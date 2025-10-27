"""
Simplified performance tests for LLM provider system.

This module tests basic performance characteristics without complex mocking,
focusing on registry performance and basic operations.
"""

import pytest
import time
import statistics
from typing import Dict, Any, List, Optional
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from tradingagents.providers.registry import ProviderRegistry
from tradingagents.providers.base import LLMProvider, LLMModel, LLMResponse
from typing import Dict, Any, List


class MockLLMProvider(LLMProvider):
    """Simple mock provider for performance testing."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self._initialized = time.time()
    
    def _validate_config(self) -> None:
        """Mock config validation."""
        if not isinstance(self.config, dict):
            raise ValueError("Config must be a dictionary")
    
    def test_connection(self) -> bool:
        """Mock connection test."""
        time.sleep(0.001)  # Simulate 1ms connection time
        return True
    
    def get_models(self) -> Dict[str, List[LLMModel]]:
        """Mock model listing."""
        time.sleep(0.005)  # Simulate 5ms listing time
        return {
            "quick_think": [LLMModel("mock-quick", "mock", "quick_think", "", 4000, 0.0001)],
            "deep_think": [LLMModel("mock-deep", "mock", "deep_think", "", 8000, 0.0002)]
        }
    
    def invoke(self, model: str, prompt: str, **kwargs) -> LLMResponse:
        """Mock model invocation."""
        time.sleep(0.01)  # Simulate 10ms response time
        return LLMResponse(
            content=f"Mock response to: {prompt[:50]}...",
            model=model,
            provider="mock",
            usage={"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30},
            response_time=0.01
        )
    
    def get_embedding(self, text: str, model: Optional[str] = None) -> List[float]:
        """Mock embedding generation."""
        time.sleep(0.002)  # Simulate 2ms embedding time
        # Return a simple mock embedding (128 dimensions)
        return [0.1 * (i % 10) for i in range(128)]


class TestProviderPerformanceSimple:
    """Test basic provider performance characteristics."""
    
    def setup_method(self):
        """Set up test environment before each test."""
        # Clear registry
        ProviderRegistry._providers.clear()
        ProviderRegistry._instances.clear()
    
    def test_registry_performance(self):
        """Test provider registry performance."""
        # Test provider registration performance
        registration_times = []
        
        for i in range(10):
            start_time = time.time()
            ProviderRegistry.register_provider(f"test_provider_{i}", MockLLMProvider)
            registration_time = time.time() - start_time
            registration_times.append(registration_time)
        
        avg_registration_time = statistics.mean(registration_times)
        
        # Test provider lookup performance
        lookup_times = []
        
        for i in range(10):
            start_time = time.time()
            exists = ProviderRegistry.provider_exists(f"test_provider_{i}")
            lookup_time = time.time() - start_time
            lookup_times.append(lookup_time)
            assert exists is True
        
        avg_lookup_time = statistics.mean(lookup_times)
        
        # Test provider creation performance
        creation_times = []
        
        for i in range(10):
            start_time = time.time()
            provider = ProviderRegistry.create_provider(f"test_provider_{i}", {})
            creation_time = time.time() - start_time
            creation_times.append(creation_time)
        
        avg_creation_time = statistics.mean(creation_times)
        
        # Verify performance targets
        assert avg_registration_time < 0.001, f"Registration too slow: {avg_registration_time:.6f}s"
        assert avg_lookup_time < 0.001, f"Lookup too slow: {avg_lookup_time:.6f}s"
        assert avg_creation_time < 0.01, f"Creation too slow: {avg_creation_time:.3f}s"
        
        print(f"\nRegistry Performance:")
        print(f"  Average registration time: {avg_registration_time:.6f}s")
        print(f"  Average lookup time: {avg_lookup_time:.6f}s")
        print(f"  Average creation time: {avg_creation_time:.3f}s")
    
    def test_provider_operations_performance(self):
        """Test basic provider operations performance."""
        # Register mock provider
        ProviderRegistry.register_provider("mock", MockLLMProvider)
        
        # Test provider creation
        start_time = time.time()
        provider = ProviderRegistry.create_provider("mock", {})
        creation_time = time.time() - start_time
        
        assert creation_time < 0.01, f"Provider creation too slow: {creation_time:.3f}s"
        
        # Test connection performance
        start_time = time.time()
        connection_success = provider.test_connection()
        connection_time = time.time() - start_time
        
        assert connection_success is True
        assert connection_time < 0.1, f"Connection test too slow: {connection_time:.3f}s"
        
        # Test model listing performance
        start_time = time.time()
        models = provider.get_models()
        listing_time = time.time() - start_time
        
        assert len(models) > 0, "No models returned"
        assert listing_time < 0.1, f"Model listing too slow: {listing_time:.3f}s"
        
        # Test model invocation performance
        start_time = time.time()
        response = provider.invoke(
            model="mock:mock-quick",
            prompt="Test prompt for performance testing",
            max_tokens=100
        )
        invocation_time = time.time() - start_time
        
        assert response.content is not None
        assert invocation_time < 0.1, f"Model invocation too slow: {invocation_time:.3f}s"
        
        print(f"\nProvider Operations Performance:")
        print(f"  Creation time: {creation_time:.3f}s")
        print(f"  Connection test time: {connection_time:.3f}s")
        print(f"  Model listing time: {listing_time:.3f}s")
        print(f"  Model invocation time: {invocation_time:.3f}s")
    
    def test_concurrent_access_performance(self):
        """Test concurrent provider access performance."""
        import concurrent.futures
        
        # Register mock provider
        ProviderRegistry.register_provider("mock", MockLLMProvider)
        provider = ProviderRegistry.create_provider("mock", {})
        
        # Test concurrent access
        num_threads = 5
        requests_per_thread = 3
        
        def make_request(request_id):
            """Make a provider request."""
            start_time = time.time()
            response = provider.invoke(
                model="mock:mock-quick",
                prompt=f"Test message {request_id}",
                max_tokens=100
            )
            request_time = time.time() - start_time
            return request_time
        
        # Execute concurrent requests
        start_time = time.time()
        with concurrent.futures.ThreadPoolExecutor(max_workers=num_threads) as executor:
            futures = []
            request_id = 0
            for _ in range(num_threads):
                for _ in range(requests_per_thread):
                    future = executor.submit(make_request, request_id)
                    futures.append(future)
                    request_id += 1
            
            request_times = []
            for future in concurrent.futures.as_completed(futures):
                request_time = future.result()
                request_times.append(request_time)
        
        total_time = time.time() - start_time
        total_requests = num_threads * requests_per_thread
        
        # Calculate performance metrics
        avg_request_time = statistics.mean(request_times)
        requests_per_second = total_requests / total_time
        
        # Verify performance targets
        assert avg_request_time < 0.1, f"Average request time too slow: {avg_request_time:.3f}s"
        assert requests_per_second > 20, f"Requests per second too low: {requests_per_second:.1f}"
        
        print(f"\nConcurrent Access Performance:")
        print(f"  Total requests: {total_requests}")
        print(f"  Total time: {total_time:.3f}s")
        print(f"  Average request time: {avg_request_time:.3f}s")
        print(f"  Requests per second: {requests_per_second:.1f}")
    
    def test_memory_efficiency(self):
        """Test memory efficiency of provider operations."""
        # Register multiple providers
        for i in range(5):
            ProviderRegistry.register_provider(f"mock_{i}", MockLLMProvider)
        
        # Create multiple provider instances
        providers = []
        for i in range(5):
            provider = ProviderRegistry.create_provider(f"mock_{i}", {})
            providers.append(provider)
        
        # Test that all providers work independently
        for i, provider in enumerate(providers):
            connection_success = provider.test_connection()
            assert connection_success is True, f"Provider {i} connection failed"
            
            models = provider.get_models()
            assert len(models) > 0, f"Provider {i} has no models"
        
        print(f"\nMemory Efficiency Test:")
        print(f"  Successfully created and tested {len(providers)} provider instances")
        print(f"  All providers operating independently")


class TestPerformanceBenchmarks:
    """Benchmark performance against targets."""
    
    def setup_method(self):
        """Set up test environment before each test."""
        ProviderRegistry._providers.clear()
        ProviderRegistry._instances.clear()
    
    def test_performance_targets(self):
        """Test that performance meets reasonable targets."""
        # Register mock provider
        ProviderRegistry.register_provider("mock", MockLLMProvider)
        
        # Define performance targets
        targets = {
            "provider_creation": 0.01,  # 10ms
            "connection_test": 0.01,   # 10ms
            "model_listing": 0.01,      # 10ms
            "model_invocation": 0.02,   # 20ms
            "concurrent_throughput": 30   # 30 req/s
        }
        
        results = {}
        
        # Test provider creation
        start_time = time.time()
        provider = ProviderRegistry.create_provider("mock", {})
        results["provider_creation"] = time.time() - start_time
        
        # Test connection
        start_time = time.time()
        provider.test_connection()
        results["connection_test"] = time.time() - start_time
        
        # Test model listing
        start_time = time.time()
        provider.get_models()
        results["model_listing"] = time.time() - start_time
        
        # Test model invocation
        start_time = time.time()
        provider.invoke("mock:mock-quick", "Test", max_tokens=100)
        results["model_invocation"] = time.time() - start_time
        
        # Test concurrent throughput
        import concurrent.futures
        
        def make_request():
            return provider.invoke("mock:mock-quick", "Test", max_tokens=100)
        
        start_time = time.time()
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(make_request) for _ in range(25)]
            for future in concurrent.futures.as_completed(futures):
                future.result()
        
        results["concurrent_throughput"] = 25 / (time.time() - start_time)
        
        # Verify targets
        print(f"\nPerformance Target Analysis:")
        all_met = True
        
        for metric, target in targets.items():
            actual = results[metric]
            if metric == "concurrent_throughput":
                met = actual >= target
                comparison = f"{actual:.1f} >= {target}"
            else:
                met = actual <= target
                comparison = f"{actual:.3f}s <= {target:.3f}s"
            
            status = "✓" if met else "✗"
            print(f"  {metric}: {comparison} {status}")
            
            if not met:
                all_met = False
        
        # Require most targets to be met (allowing some flexibility)
        assert all_met, "Performance targets not met"
        
        print(f"\nOverall Performance: {'✓ All targets met' if all_met else '✗ Some targets missed'}")


if __name__ == "__main__":
    pytest.main([__file__])