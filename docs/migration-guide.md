# Migration Guide: Adopting Chutes.ai Provider

## Overview

This guide helps existing users migrate from OpenAI-only configurations to the new multi-provider system that supports both OpenAI and Chutes.ai. The migration is designed to be backward compatible and can be completed incrementally.

## Table of Contents

1. [Migration Overview](#migration-overview)
2. [Pre-Migration Checklist](#pre-migration-checklist)
3. [Step-by-Step Migration](#step-by-step-migration)
4. [Configuration Migration](#configuration-migration)
5. [Code Migration](#code-migration)
6. [Testing and Validation](#testing-and-validation)
7. [Rollback Procedures](#rollback-procedures)
8. [Common Migration Issues](#common-migration-issues)
9. [Post-Migration Optimization](#post-migration-optimization)

## Migration Overview

### What's Changing

- **Before**: Single provider (OpenAI) with direct API calls
- **After**: Multi-provider system with abstraction layer supporting OpenAI and Chutes.ai

### Benefits of Migration

1. **Cost Optimization**: Choose the most cost-effective provider for each task
2. **Vendor Diversification**: Reduce dependency on single provider
3. **Performance Options**: Leverage different model capabilities
4. **Future-Proof**: Easy to add new providers
5. **Backward Compatibility**: Existing code continues to work

### Migration Approaches

| Approach | Time | Risk | Recommendation |
|----------|------|------|----------------|
| **Big Bang** | 1-2 hours | High | Small projects, experienced teams |
| **Incremental** | 1-2 days | Low | Production systems, large teams |
| **Parallel** | 2-3 days | Medium | Critical systems, zero downtime |

## Pre-Migration Checklist

### 1. Backup Current Configuration

```bash
# Backup environment files
cp .env .env.backup.$(date +%Y%m%d)

# Backup configuration files
cp -r config/ config.backup.$(date +%Y%m%d)/

# Backup custom code
find . -name "*.py" -path "*/custom/*" -exec cp --parents {} /tmp/custom_backup/ \;

# Document current settings
env | grep -E "(OPENAI|API)" > current_env_vars.txt
```

### 2. Inventory Current Usage

Create an inventory of your current OpenAI usage:

```python
# inventory_usage.py
import os
import re
from pathlib import Path

def find_openai_usage():
    """Find all OpenAI usage in codebase"""
    openai_patterns = [
        r'openai\.api_key',
        r'OPENAI_API_KEY',
        r'gpt-[34]',
        r'text-embedding-ada',
        r'openai\.ChatCompletion',
        r'openai\.Embedding'
    ]
    
    usage_report = {
        'files': [],
        'models': set(),
        'api_keys': set(),
        'endpoints': set()
    }
    
    for py_file in Path('.').rglob('*.py'):
        if 'venv' in str(py_file) or '__pycache__' in str(py_file):
            continue
            
        content = py_file.read_text()
        matches = []
        
        for pattern in openai_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                matches.append(pattern)
        
        if matches:
            usage_report['files'].append({
                'file': str(py_file),
                'patterns': matches
            })
            
            # Extract model names
            models = re.findall(r'gpt-[34](?:-[\w-]+)?', content)
            usage_report['models'].update(models)
    
    return usage_report

if __name__ == "__main__":
    report = find_openai_usage()
    print("OpenAI Usage Inventory:")
    print(f"Files with OpenAI usage: {len(report['files'])}")
    print(f"Models found: {report['models']}")
```

### 3. Test Current System

```bash
# Run existing tests
python -m pytest tests/ -v

# Test current functionality
python cli/main.py --model gpt-4 --prompt "Test migration readiness"

# Check performance baseline
python scripts/performance_test.py --baseline
```

### 4. Prepare Chutes.ai Account

1. **Sign up for Chutes.ai account**
2. **Generate API key**
3. **Note rate limits and pricing**
4. **Test basic connectivity**

```bash
# Test Chutes.ai connectivity
curl -H "Authorization: Bearer YOUR_CHUTES_API_KEY" \
     https://api.chutes.ai/v1/models
```

## Step-by-Step Migration

### Step 1: Update Environment Variables

Add Chutes.ai configuration while keeping OpenAI:

```bash
# .env
# Existing OpenAI configuration (keep unchanged)
OPENAI_API_KEY=sk-your-existing-openai-key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_TIMEOUT=30

# New Chutes.ai configuration
CHUTES_API_KEY=your-new-chutes-key
CHUTES_BASE_URL=https://api.chutes.ai/v1
CHUTES_TIMEOUT=30

# Provider selection (optional)
DEFAULT_PROVIDER=openai  # Keep OpenAI as default initially
FALLBACK_PROVIDER=openai  # Fallback to OpenAI if Chutes fails
```

### Step 2: Update Configuration Files

Create or update `config/llm_providers.yaml`:

```yaml
providers:
  # Existing OpenAI configuration
  openai:
    api_key: ${OPENAI_API_KEY}
    base_url: ${OPENAI_BASE_URL:-https://api.openai.com/v1}
    timeout: ${OPENAI_TIMEOUT:-30}
    models:
      quick_think: ["gpt-3.5-turbo", "gpt-4"]
      deep_think: ["gpt-4", "gpt-4-turbo"]
    embeddings:
      model: "text-embedding-ada-002"
      dimensions: 1536
  
  # New Chutes.ai configuration
  chutes:
    api_key: ${CHUTES_API_KEY}
    base_url: ${CHUTES_BASE_URL:-https://api.chutes.ai/v1}
    timeout: ${CHUTES_TIMEOUT:-30}
    models:
      quick_think: ["auto-discover"]
      deep_think: ["auto-discover"]
    embeddings:
      enabled: false

# Global settings
default_provider: "openai"  # Keep OpenAI as default
fallback_provider: "openai"
```

### Step 3: Test Provider Configuration

```bash
# Test OpenAI still works
python cli/main.py --test-provider openai

# Test Chutes.ai configuration
python cli/main.py --test-provider chutes

# List available models from both providers
python cli/main.py --list-models

# Test Chutes.ai model explicitly
python cli/main.py --provider chutes --model aa5ff190-f995-5edf-9331-ea8fc5734f3e --prompt "Migration test"
```

### Step 4: Update Code (Incremental)

#### Option A: Minimal Changes (Recommended)

Keep existing code working with minimal updates:

```python
# Before (direct OpenAI usage)
import openai

def analyze_text(text):
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "user", "content": text}]
    )
    return response.choices[0].message.content

# After (using provider abstraction)
from tradingagents.providers.registry import ProviderRegistry

def analyze_text(text):
    registry = ProviderRegistry()
    provider = registry.get_provider("openai")  # Still uses OpenAI
    response = provider.invoke("gpt-4", text)
    return response.content
```

#### Option B: Gradual Provider Migration

Slowly introduce Chutes.ai for specific use cases:

```python
from tradingagents.providers.registry import ProviderRegistry

class TextAnalyzer:
    def __init__(self):
        self.registry = ProviderRegistry()
        # Start with OpenAI for compatibility
        self.provider = self.registry.get_provider("openai")
    
    def analyze_with_fallback(self, text, preferred_provider="openai"):
        try:
            # Try preferred provider first
            provider = self.registry.get_provider(preferred_provider)
            if preferred_provider == "chutes":
                model = "aa5ff190-f995-5edf-9331-ea8fc5734f3e"
            else:
                model = "gpt-4"
            
            response = provider.invoke(model, text)
            return response.content
        except Exception as e:
            print(f"Failed with {preferred_provider}: {e}")
            # Fallback to OpenAI
            fallback_provider = self.registry.get_provider("openai")
            response = fallback_provider.invoke("gpt-4", text)
            return response.content
    
    def migrate_specific_task(self, text):
        """Migrate only specific tasks to Chutes.ai"""
        if "quick_analysis" in text.lower():
            # Use Chutes.ai for quick analysis
            return self.analyze_with_fallback(text, "chutes")
        else:
            # Keep OpenAI for complex tasks
            return self.analyze_with_fallback(text, "openai")
```

### Step 5: Update CLI Usage

Gradually update CLI commands:

```bash
# Phase 1: Keep using OpenAI (no changes)
python cli/main.py --model gpt-4 --prompt "Analyze AAPL"

# Phase 2: Test Chutes.ai alongside OpenAI
python cli/main.py --provider chutes --model aa5ff190-f995-5edf-9331-ea8fc5734f3e --prompt "Analyze AAPL"

# Phase 3: Use provider selection based on task
python cli/main.py --provider auto --prompt "Quick market summary"  # Uses Chutes.ai
python cli/main.py --provider auto --prompt "Deep technical analysis"  # Uses OpenAI
```

### Step 6: Update Web UI Configuration

Update Web UI to support both providers:

```python
# webui/components/model_selector.py
from tradingagents.providers.registry import ProviderRegistry

def get_model_options():
    """Get model options for both providers"""
    registry = ProviderRegistry()
    all_models = registry.get_all_models()
    
    options = []
    for provider_name, model_dict in all_models.items():
        provider_group = {
            'label': provider_name.title(),
            'value': provider_name,
            'children': []
        }
        
        for model_type, model_list in model_dict.items():
            for model in model_list:
                display_name = f"{provider_name.title()} - {model.name}"
                provider_group['children'].append({
                    'label': display_name,
                    'value': f"{provider_name}:{model.name}"
                })
        
        options.append(provider_group)
    
    return options
```

## Configuration Migration

### Environment Variable Mapping

| Old Variable | New Variable | Migration Action |
|-------------|--------------|------------------|
| `OPENAI_API_KEY` | `OPENAI_API_KEY` | Keep unchanged |
| N/A | `CHUTES_API_KEY` | Add new variable |
| N/A | `DEFAULT_PROVIDER` | Add (optional) |
| N/A | `FALLBACK_PROVIDER` | Add (optional) |

### Configuration File Migration

#### From Simple .env to YAML

**Before (.env only):**
```bash
OPENAI_API_KEY=sk-key-here
```

**After (.env + YAML):**
```bash
# .env
OPENAI_API_KEY=sk-key-here
CHUTES_API_KEY=chutes-key-here
```

```yaml
# config/llm_providers.yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
  chutes:
    api_key: ${CHUTES_API_KEY}
```

### Model Configuration Migration

**Before (hardcoded models):**
```python
MODELS = {
    "quick": "gpt-3.5-turbo",
    "deep": "gpt-4"
}
```

**After (provider-aware models):**
```python
from tradingagents.providers.registry import ProviderRegistry

def get_model_for_task(task_type, provider="openai"):
    registry = ProviderRegistry()
    models = registry.get_provider(provider).get_models()
    
    if task_type == "quick":
        return models["quick_think"][0].name
    elif task_type == "deep":
        return models["deep_think"][0].name
```

## Code Migration

### 1. Import Statement Updates

**Before:**
```python
import openai
from openai import ChatCompletion, Embedding
```

**After:**
```python
from tradingagents.providers.registry import ProviderRegistry
from tradingagents.providers.base import LLMProvider, LLMResponse
```

### 2. API Call Migration

**Before:**
```python
def generate_text(prompt, model="gpt-4"):
    response = openai.ChatCompletion.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )
    return response.choices[0].message.content
```

**After:**
```python
def generate_text(prompt, model="gpt-4", provider="openai"):
    registry = ProviderRegistry()
    llm_provider = registry.get_provider(provider)
    
    response = llm_provider.invoke(
        model=model,
        prompt=prompt,
        temperature=0.7
    )
    return response.content
```

### 3. Embedding Migration

**Before:**
```python
def get_embedding(text):
    response = openai.Embedding.create(
        model="text-embedding-ada-002",
        input=text
    )
    return response['data'][0]['embedding']
```

**After:**
```python
def get_embedding(text, provider="openai"):
    registry = ProviderRegistry()
    llm_provider = registry.get_provider(provider)
    
    # Note: Chutes.ai doesn't support embeddings, will fallback to OpenAI
    return llm_provider.get_embedding(text)
```

### 4. Error Handling Migration

**Before:**
```python
try:
    response = openai.ChatCompletion.create(...)
except openai.error.RateLimitError:
    print("Rate limit exceeded")
except openai.error.APIError as e:
    print(f"API error: {e}")
```

**After:**
```python
from tradingagents.providers.base import LLMProviderAPIError, LLMProviderConfigError

try:
    registry = ProviderRegistry()
    provider = registry.get_provider("openai")
    response = provider.invoke(...)
except LLMProviderAPIError as e:
    print(f"Provider API error: {e}")
    # Try fallback provider
    fallback = registry.get_provider("chutes")
    response = fallback.invoke(...)
except LLMProviderConfigError as e:
    print(f"Configuration error: {e}")
```

## Testing and Validation

### 1. Unit Test Migration

**Before:**
```python
def test_openai_api():
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": "test"}]
    )
    assert response.choices[0].message.content is not None
```

**After:**
```python
def test_provider_api():
    registry = ProviderRegistry()
    provider = registry.get_provider("openai")
    
    response = provider.invoke("gpt-3.5-turbo", "test")
    assert response.content is not None
    assert response.provider == "openai"
    assert response.model == "gpt-3.5-turbo"

def test_chutes_provider():
    registry = ProviderRegistry()
    provider = registry.get_provider("chutes")
    
    # Test connection
    assert provider.test_connection()
    
    # Test model listing
    models = provider.get_models()
    assert len(models) > 0
```

### 2. Integration Test Migration

```python
def test_multi_provider_workflow():
    """Test workflow using both providers"""
    registry = ProviderRegistry()
    
    # Test OpenAI
    openai_provider = registry.get_provider("openai")
    openai_response = openai_provider.invoke("gpt-3.5-turbo", "Test prompt")
    
    # Test Chutes.ai
    chutes_provider = registry.get_provider("chutes")
    chutes_response = chutes_provider.invoke(
        "aa5ff190-f995-5edf-9331-ea8fc5734f3e", 
        "Test prompt"
    )
    
    # Both should return valid responses
    assert openai_response.content is not None
    assert chutes_response.content is not None
    
    # Test fallback
    with patch.object(chutes_provider, 'invoke', side_effect=LLMProviderAPIError("API Error")):
        # Should fallback to OpenAI
        response = chutes_provider.invoke("model", "test")  # Will fallback
        assert response.provider == "openai"
```

### 3. Performance Validation

```python
def test_migration_performance():
    """Ensure migration doesn't degrade performance"""
    import time
    
    registry = ProviderRegistry()
    
    # Test OpenAI performance
    start_time = time.time()
    openai_provider = registry.get_provider("openai")
    response = openai_provider.invoke("gpt-3.5-turbo", "Performance test")
    openai_time = time.time() - start_time
    
    # Test Chutes.ai performance
    start_time = time.time()
    chutes_provider = registry.get_provider("chutes")
    response = chutes_provider.invoke("aa5ff190-f995-5edf-9331-ea8fc5734f3e", "Performance test")
    chutes_time = time.time() - start_time
    
    # Performance should be within acceptable range
    assert openai_time < 5.0  # 5 seconds max
    assert chutes_time < 5.0   # 5 seconds max
    
    print(f"OpenAI: {openai_time:.2f}s, Chutes.ai: {chutes_time:.2f}s")
```

### 4. End-to-End Validation

```bash
# Run full test suite
python -m pytest tests/ -v --tb=short

# Test CLI with both providers
python cli/main.py --provider openai --model gpt-4 --prompt "E2E test"
python cli/main.py --provider chutes --model aa5ff190-f995-5edf-9331-ea8fc5734f3e --prompt "E2E test"

# Test Web UI integration
python -m pytest tests/integration/test_webui_integration.py -v

# Test performance benchmarks
python scripts/performance_test.py --compare-baseline
```

## Rollback Procedures

### Immediate Rollback (5 minutes)

If migration causes critical issues:

```bash
# 1. Restore original .env file
cp .env.backup.20231026 .env

# 2. Remove YAML configuration
mv config/llm_providers.yaml config/llm_providers.yaml.disabled

# 3. Restart services
systemctl restart trading-agents  # or equivalent

# 4. Verify functionality
python cli/main.py --model gpt-4 --prompt "Rollback test"
```

### Partial Rollback (30 minutes)

If only Chutes.ai integration fails:

```bash
# 1. Disable Chutes.ai provider
sed -i 's/CHUTES_API_KEY=.*/# CHUTES_API_KEY=disabled/' .env

# 2. Update YAML to remove Chutes.ai
cat > config/llm_providers.yaml << EOF
providers:
  openai:
    api_key: \${OPENAI_API_KEY}
    base_url: https://api.openai.com/v1
    timeout: 30
    models:
      quick_think: ["gpt-3.5-turbo", "gpt-4"]
      deep_think: ["gpt-4", "gpt-4-turbo"]

default_provider: "openai"
fallback_provider: "openai"
EOF

# 3. Test OpenAI still works
python cli/main.py --test-provider openai
```

### Code Rollback (1 hour)

If code changes cause issues:

```bash
# 1. Use git to revert changes
git log --oneline -10  # Find pre-migration commit
git revert <migration-commit-hash>

# 2. Or use git reset (if not pushed)
git reset --hard <pre-migration-commit>

# 3. Re-run tests
python -m pytest tests/ -v

# 4. Redeploy
./deploy.sh
```

## Common Migration Issues

### 1. Import Errors

**Issue:** `ImportError: No module named 'tradingagents.providers'`

**Solution:**
```bash
# Ensure you're in the correct directory
cd /path/to/trading-agents

# Install/update dependencies
pip install -e .

# Check Python path
python -c "import sys; print(sys.path)"
```

### 2. Configuration Not Found

**Issue:** `Configuration file not found: config/llm_providers.yaml`

**Solution:**
```bash
# Create config directory
mkdir -p config

# Create basic configuration
cat > config/llm_providers.yaml << EOF
providers:
  openai:
    api_key: \${OPENAI_API_KEY}
default_provider: "openai"
EOF
```

### 3. API Key Issues

**Issue:** `CHUTES_API_KEY not found in configuration`

**Solution:**
```bash
# Check environment variables
env | grep CHUTES

# Add to .env file
echo "CHUTES_API_KEY=your-key-here" >> .env

# Reload environment
source .env
```

### 4. Model Not Found

**Issue:** `Model 'uuid-model' not found`

**Solution:**
```bash
# List available models
python cli/main.py --list-models --provider chutes

# Validate UUID format
python -c "
import re
uuid = 'aa5ff190-f995-5edf-9331-ea8fc5734f3e'
if re.match(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', uuid):
    print('Valid UUID')
else:
    print('Invalid UUID format')
"
```

### 5. Performance Degradation

**Issue:** Slower response times after migration

**Solution:**
```yaml
# Optimize caching in config
caching:
  enabled: true
  ttl: 300
  max_size: 1000

# Adjust timeouts
providers:
  openai:
    timeout: 15  # Reduce from 30
  chutes:
    timeout: 15  # Reduce from 30
```

## Post-Migration Optimization

### 1. Cost Optimization

Configure cost-aware provider selection:

```yaml
provider_selection:
  strategy: "cost_optimized"
  weights:
    openai: 0.4  # Use less due to higher cost
    chutes: 0.6  # Use more due to lower cost

monitoring:
  track_costs: true
  cost_alerts:
    daily_limit: 100.0  # USD
```

### 2. Performance Optimization

Implement intelligent caching:

```yaml
caching:
  enabled: true
  ttl: 600  # 10 minutes
  max_size: 5000
  strategy: "lru"
  
  # Cache different content types differently
  cache_embeddings: true
  cache_model_lists: true
  cache_responses: false  # Don't cache dynamic responses
```

### 3. Reliability Optimization

Set up proper failover:

```yaml
provider_selection:
  strategy: "balanced"
  failover:
    enabled: true
    threshold: 0.05  # Switch if 5% error rate
    cooldown: 300     # Wait 5 minutes before retrying failed provider

providers:
  openai:
    max_retries: 3
    retry_delay: 1
  chutes:
    max_retries: 3
    retry_delay: 2
```

### 4. Monitoring and Alerting

Set up comprehensive monitoring:

```yaml
monitoring:
  enabled: true
  metrics_endpoint: "http://localhost:9090/metrics"
  track_costs: true
  track_performance: true
  alert_thresholds:
    error_rate: 0.02      # 2%
    response_time: 2.0     # 2 seconds
    cost_per_hour: 20.0    # $20/hour
```

### 5. Advanced Configuration

Implement provider-specific optimizations:

```yaml
providers:
  openai:
    # Use for complex tasks requiring high accuracy
    preferred_tasks: ["deep_analysis", "risk_assessment", "compliance"]
    models:
      deep_think: ["gpt-4-turbo"]  # Use best model for important tasks
  
  chutes:
    # Use for quick, high-volume tasks
    preferred_tasks: ["quick_analysis", "summarization", "data_extraction"]
    rate_limits:
      requests_per_minute: 1000  # Higher limits for bulk processing
```

## Conclusion

This migration guide provides a comprehensive path for adopting the Chutes.ai provider while maintaining system stability and performance. Key takeaways:

1. **Start Small**: Begin with testing and gradual adoption
2. **Maintain Backward Compatibility**: Keep OpenAI as fallback
3. **Monitor Performance**: Track costs, latency, and error rates
4. **Plan Rollback**: Have clear rollback procedures ready
5. **Optimize Gradually**: Fine-tune configuration based on usage patterns

### Next Steps

1. **Complete Migration**: Follow the step-by-step process
2. **Monitor Performance**: Set up alerts and dashboards
3. **Optimize Configuration**: Tune based on actual usage
4. **Train Team**: Ensure team understands new system
5. **Document Learnings**: Record migration experience for future reference

For additional support:
- Review the [Implementation Guide](provider-implementation-guide.md)
- Check the [User Configuration Guide](user-configuration-guide.md)
- Consult the [Troubleshooting FAQ](troubleshooting-faq.md)
- Join community discussions for shared experiences