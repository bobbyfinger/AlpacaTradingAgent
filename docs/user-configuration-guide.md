# User Configuration Guide

## Overview

This guide provides comprehensive instructions for configuring the Trading Agents system to work with multiple LLM providers, including OpenAI and Chutes.ai. The configuration system is designed to be flexible, secure, and easy to manage.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Environment Variables](#environment-variables)
3. [YAML Configuration](#yaml-configuration)
4. [Provider-Specific Setup](#provider-specific-setup)
5. [Advanced Configuration](#advanced-configuration)
6. [Security Best Practices](#security-best-practices)
7. [Common Configuration Scenarios](#common-configuration-scenarios)
8. [Troubleshooting](#troubleshooting)
9. [FAQ](#faq)

## Quick Start

### 1. Basic Setup (5 minutes)

```bash
# Clone and navigate to project
cd /path/to/trading-agents

# Copy environment template
cp env.sample .env

# Edit .env file with your API keys
nano .env
```

Add your API keys to `.env`:

```bash
# OpenAI Configuration
OPENAI_API_KEY=sk-your-openai-api-key-here

# Chutes.ai Configuration  
CHUTES_API_KEY=your-chutes-api-key-here

# Optional: Default provider
DEFAULT_PROVIDER=openai
```

### 2. Test Configuration

```bash
# Test OpenAI provider
python cli/main.py --test-provider openai

# Test Chutes.ai provider
python cli/main.py --test-provider chutes

# List available models
python cli/main.py --list-models
```

### 3. Run Analysis

```bash
# Use OpenAI model
python cli/main.py --model gpt-4 --prompt "Analyze AAPL stock"

# Use Chutes.ai model
python cli/main.py --model aa5ff190-f995-5edf-9331-ea8fc5734f3e --prompt "Analyze AAPL stock"
```

## Environment Variables

### Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key for GPT models | `sk-proj-abc123...` |
| `CHUTES_API_KEY` | Chutes.ai API key for UUID models | `chutes-xyz789...` |

### Optional Variables

| Variable | Description | Default | Example |
|----------|-------------|---------|---------|
| `DEFAULT_PROVIDER` | Default LLM provider | `openai` | `chutes` |
| `FALLBACK_PROVIDER` | Fallback provider if default fails | `openai` | `openai` |
| `OPENAI_BASE_URL` | Custom OpenAI API endpoint | `https://api.openai.com/v1` | `https://custom.openai.com/v1` |
| `CHUTES_BASE_URL` | Custom Chutes.ai API endpoint | `https://api.chutes.ai/v1` | `https://custom.chutes.ai/v1` |
| `OPENAI_TIMEOUT` | OpenAI request timeout (seconds) | `30` | `60` |
| `CHUTES_TIMEOUT` | Chutes.ai request timeout (seconds) | `30` | `45` |
| `LOG_LEVEL` | Logging verbosity | `INFO` | `DEBUG` |

### Setting Environment Variables

#### Method 1: .env File (Recommended)

Create `.env` file in project root:

```bash
# .env
OPENAI_API_KEY=sk-your-openai-key
CHUTES_API_KEY=your-chutes-key
DEFAULT_PROVIDER=openai
LOG_LEVEL=INFO
```

#### Method 2: Shell Environment

```bash
# Linux/macOS
export OPENAI_API_KEY="sk-your-openai-key"
export CHUTES_API_KEY="your-chutes-key"
export DEFAULT_PROVIDER="openai"

# Windows PowerShell
$env:OPENAI_API_KEY="sk-your-openai-key"
$env:CHUTES_API_KEY="your-chutes-key"
$env:DEFAULT_PROVIDER="openai"
```

#### Method 3: System Environment

Add to your shell profile (`~/.bashrc`, `~/.zshrc`, etc.):

```bash
# ~/.bashrc or ~/.zshrc
export OPENAI_API_KEY="sk-your-openai-key"
export CHUTES_API_KEY="your-chutes-key"
export DEFAULT_PROVIDER="openai"
```

## YAML Configuration

### Configuration File Location

The system looks for configuration files in this order:
1. `config/llm_providers.yaml` (project-specific)
2. `~/.config/trading-agents/llm_providers.yaml` (user-specific)
3. `/etc/trading-agents/llm_providers.yaml` (system-wide)

### Basic YAML Configuration

Create `config/llm_providers.yaml`:

```yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    base_url: https://api.openai.com/v1
    timeout: 30
    models:
      quick_think: ["gpt-3.5-turbo", "gpt-4"]
      deep_think: ["gpt-4", "gpt-4-turbo"]
    embeddings:
      model: "text-embedding-ada-002"
      dimensions: 1536
  
  chutes:
    api_key: ${CHUTES_API_KEY}
    base_url: https://api.chutes.ai/v1
    timeout: 30
    models:
      quick_think: ["auto-discover"]
      deep_think: ["auto-discover"]
    embeddings:
      enabled: false

# Global settings
default_provider: "openai"
fallback_provider: "openai"
logging:
  level: "INFO"
  file: "logs/provider.log"

# Performance settings
caching:
  enabled: true
  ttl: 300  # 5 minutes
  max_size: 100
```

### Advanced YAML Configuration

```yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    base_url: ${OPENAI_BASE_URL:-https://api.openai.com/v1}
    timeout: ${OPENAI_TIMEOUT:-30}
    max_retries: 3
    retry_delay: 1
    models:
      quick_think:
        - name: "gpt-3.5-turbo"
          cost_per_1k_tokens: 0.002
          max_tokens: 4096
        - name: "gpt-4"
          cost_per_1k_tokens: 0.03
          max_tokens: 8192
      deep_think:
        - name: "gpt-4"
          cost_per_1k_tokens: 0.03
          max_tokens: 8192
        - name: "gpt-4-turbo"
          cost_per_1k_tokens: 0.01
          max_tokens: 128000
    embeddings:
      model: "text-embedding-ada-002"
      dimensions: 1536
      batch_size: 100
    rate_limits:
      requests_per_minute: 3500
      tokens_per_minute: 90000

  chutes:
    api_key: ${CHUTES_API_KEY}
    base_url: ${CHUTES_BASE_URL:-https://api.chutes.ai/v1}
    timeout: ${CHUTES_TIMEOUT:-30}
    max_retries: 3
    retry_delay: 2
    models:
      quick_think: ["auto-discover"]
      deep_think: ["auto-discover"]
    embeddings:
      enabled: false
    rate_limits:
      requests_per_minute: 1000
      tokens_per_minute: 60000

# Multi-provider settings
provider_selection:
  strategy: "cost_optimized"  # "cost_optimized", "performance", "balanced"
  weights:
    openai: 0.7
    chutes: 0.3

# Monitoring and analytics
monitoring:
  enabled: true
  metrics_endpoint: "http://localhost:9090/metrics"
  track_costs: true
  track_performance: true
  alert_thresholds:
    error_rate: 0.05  # 5%
    response_time: 5.0  # seconds
    cost_per_hour: 10.0  # USD

# Security settings
security:
  encrypt_keys: true
  key_rotation_days: 90
  audit_logging: true
  allowed_ips: []  # Empty means allow all
```

## Provider-Specific Setup

### OpenAI Provider Setup

#### 1. Get API Key

1. Visit [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Create new API key
5. Copy key securely

#### 2. Configure OpenAI

**Environment Variables:**
```bash
export OPENAI_API_KEY="sk-your-actual-api-key"
export OPENAI_BASE_URL="https://api.openai.com/v1"  # Optional
export OPENAI_TIMEOUT="30"  # Optional
```

**YAML Configuration:**
```yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    base_url: https://api.openai.com/v1
    timeout: 30
    models:
      quick_think: ["gpt-3.5-turbo", "gpt-4"]
      deep_think: ["gpt-4", "gpt-4-turbo"]
```

#### 3. Test OpenAI Configuration

```bash
# Test connection
python cli/main.py --test-provider openai

# Test specific model
python cli/main.py --provider openai --model gpt-4 --prompt "Hello, test message"
```

### Chutes.ai Provider Setup

#### 1. Get API Key

1. Visit [Chutes.ai Platform](https://chutes.ai/)
2. Sign up or log in
3. Navigate to API Keys section
4. Create new API key
5. Copy key securely

#### 2. Configure Chutes.ai

**Environment Variables:**
```bash
export CHUTES_API_KEY="your-actual-chutes-api-key"
export CHUTES_BASE_URL="https://api.chutes.ai/v1"  # Optional
export CHUTES_TIMEOUT="30"  # Optional
```

**YAML Configuration:**
```yaml
providers:
  chutes:
    api_key: ${CHUTES_API_KEY}
    base_url: https://api.chutes.ai/v1
    timeout: 30
    models:
      quick_think: ["auto-discover"]
      deep_think: ["auto-discover"]
```

#### 3. Test Chutes.ai Configuration

```bash
# Test connection
python cli/main.py --test-provider chutes

# List available models (auto-discovery)
python cli/main.py --list-models --provider chutes

# Test specific model
python cli/main.py --provider chutes --model aa5ff190-f995-5edf-9331-ea8fc5734f3e --prompt "Hello, test message"
```

## Advanced Configuration

### Multi-Provider Load Balancing

Configure automatic load balancing between providers:

```yaml
provider_selection:
  strategy: "cost_optimized"  # Options: "cost_optimized", "performance", "balanced"
  weights:
    openai: 0.6
    chutes: 0.4
  failover:
    enabled: true
    threshold: 0.1  # Switch providers if error rate exceeds 10%
```

### Custom Model Mappings

Define custom model aliases and mappings:

```yaml
model_mappings:
  # Quick aliases
  gpt3: "gpt-3.5-turbo"
  gpt4: "gpt-4"
  
  # Provider-specific aliases
  fast: 
    openai: "gpt-3.5-turbo"
    chutes: "aa5ff190-f995-5edf-9331-ea8fc5734f3e"
  
  # Quality tiers
  quality:
    low: "gpt-3.5-turbo"
    medium: "gpt-4"
    high: "gpt-4-turbo"
```

### Rate Limiting and Throttling

Configure rate limits per provider:

```yaml
providers:
  openai:
    rate_limits:
      requests_per_minute: 3500
      tokens_per_minute: 90000
      concurrent_requests: 5
    backoff_strategy: "exponential"
    max_backoff: 60  # seconds
  
  chutes:
    rate_limits:
      requests_per_minute: 1000
      tokens_per_minute: 60000
      concurrent_requests: 3
    backoff_strategy: "linear"
    max_backoff: 30  # seconds
```

### Caching Configuration

Optimize performance with intelligent caching:

```yaml
caching:
  enabled: true
  ttl: 300  # Cache TTL in seconds
  max_size: 1000  # Maximum cache entries
  strategy: "lru"  # "lru", "lfu", "fifo"
  
  # Cache-specific responses
  cache_embeddings: true
  cache_model_lists: true
  cache_provider_configs: false
  
  # Cache storage
  storage:
    type: "memory"  # "memory", "redis", "file"
    redis_url: "redis://localhost:6379/0"
    file_path: "cache/provider_cache.db"
```

## Security Best Practices

### 1. API Key Security

**Never commit API keys to version control:**

```bash
# Add to .gitignore
echo ".env" >> .gitignore
echo "config/secrets.yaml" >> .gitignore
```

**Use environment variables for sensitive data:**

```yaml
# Good: Use environment variables
providers:
  openai:
    api_key: ${OPENAI_API_KEY}

# Bad: Hardcoded keys
providers:
  openai:
    api_key: sk-hardcoded-key-here
```

### 2. Key Rotation

Implement regular key rotation:

```yaml
security:
  key_rotation_days: 90
  backup_keys:
    openai: ${OPENAI_BACKUP_KEY}
    chutes: ${CHUTES_BACKUP_KEY}
  rotation_notification: "admin@company.com"
```

### 3. Access Control

Restrict API access by IP or user:

```yaml
security:
  allowed_ips:
    - "192.168.1.0/24"
    - "10.0.0.0/8"
  allowed_users:
    - "trading-bot@company.com"
  audit_logging: true
  log_retention_days: 30
```

### 4. Encryption

Enable encryption for stored configurations:

```yaml
security:
  encrypt_keys: true
  encryption_key: ${ENCRYPTION_KEY}
  key_derivation: "pbkdf2"
  salt: ${ENCRYPTION_SALT}
```

## Common Configuration Scenarios

### Scenario 1: Development Environment

Quick setup for local development:

```yaml
# config/llm_providers.yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    timeout: 10
    models:
      quick_think: ["gpt-3.5-turbo"]
      deep_think: ["gpt-4"]

default_provider: "openai"
logging:
  level: "DEBUG"
caching:
  enabled: false  # Disable caching for development
```

### Scenario 2: Production Environment

Robust configuration for production:

```yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    timeout: 60
    max_retries: 5
    rate_limits:
      requests_per_minute: 3000
      tokens_per_minute: 80000
  
  chutes:
    api_key: ${CHUTES_API_KEY}
    timeout: 45
    max_retries: 3
    rate_limits:
      requests_per_minute: 800
      tokens_per_minute: 50000

default_provider: "openai"
fallback_provider: "chutes"

monitoring:
  enabled: true
  track_costs: true
  alert_thresholds:
    error_rate: 0.02
    response_time: 3.0

security:
  encrypt_keys: true
  audit_logging: true
```

### Scenario 3: Cost-Optimized Setup

Minimize costs while maintaining quality:

```yaml
provider_selection:
  strategy: "cost_optimized"
  weights:
    openai: 0.3  # Use less expensive models
    chutes: 0.7  # Prefer Chutes.ai for cost savings

model_mappings:
  budget:
    low: "gpt-3.5-turbo"
    medium: "aa5ff190-f995-5edf-9331-ea8fc5734f3e"
    high: "gpt-4"

caching:
  enabled: true
  ttl: 1800  # 30 minutes for cost savings

monitoring:
  track_costs: true
  cost_alerts:
    hourly_limit: 50.0  # USD
    daily_limit: 500.0  # USD
```

### Scenario 4: High-Performance Setup

Optimize for speed and reliability:

```yaml
providers:
  openai:
    timeout: 10
    max_retries: 2
    rate_limits:
      concurrent_requests: 10
  
  chutes:
    timeout: 8
    max_retries: 2
    rate_limits:
      concurrent_requests: 8

provider_selection:
  strategy: "performance"
  weights:
    openai: 0.5
    chutes: 0.5

caching:
  enabled: true
  ttl: 60  # Short TTL for fresh responses
  max_size: 5000
  strategy: "lru"

monitoring:
  track_performance: true
  alert_thresholds:
    response_time: 1.0  # 1 second
```

## Troubleshooting

### Common Configuration Issues

#### 1. API Key Not Found

**Error:** `OPENAI_API_KEY not found in configuration`

**Solutions:**
```bash
# Check if environment variable is set
echo $OPENAI_API_KEY

# Set the variable
export OPENAI_API_KEY="your-key-here"

# Or add to .env file
echo "OPENAI_API_KEY=your-key-here" >> .env
```

#### 2. Invalid YAML Syntax

**Error:** `yaml.scanner.ScannerError`

**Solution:** Use YAML validator and check indentation:

```yaml
# Correct indentation
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    timeout: 30

# Incorrect indentation
providers:
openai:
  api_key: ${OPENAI_API_KEY}
```

#### 3. Provider Connection Failed

**Error:** `Connection test failed for OpenAIProvider`

**Solutions:**
```bash
# Test network connectivity
curl -I https://api.openai.com/v1/models

# Check API key validity
python cli/main.py --test-provider openai

# Verify timeout settings
export OPENAI_TIMEOUT=60
```

#### 4. Model Not Found

**Error:** `Model 'invalid-model' not found`

**Solutions:**
```bash
# List available models
python cli/main.py --list-models

# Check model spelling
python cli/main.py --model gpt-4 --prompt "test"

# For Chutes.ai, verify UUID format
python -c "
import re
uuid = 'aa5ff190-f995-5edf-9331-ea8fc5734f3e'
print('Valid UUID' if re.match(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', uuid) else 'Invalid UUID')
"
```

### Debug Mode

Enable detailed logging for troubleshooting:

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG

# Or in YAML
logging:
  level: "DEBUG"
  file: "logs/debug.log"
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
```

### Configuration Validation

Validate your configuration before running:

```bash
# Validate all providers
python cli/main.py --validate-config

# Test specific provider
python cli/main.py --test-provider openai
python cli/main.py --test-provider chutes

# Check model availability
python cli/main.py --list-models --provider openai
python cli/main.py --list-models --provider chutes
```

## FAQ

### Q: How do I switch between providers?

**A:** Use the `--provider` flag or set `DEFAULT_PROVIDER`:

```bash
# Command line
python cli/main.py --provider chutes --model uuid-here --prompt "test"

# Environment variable
export DEFAULT_PROVIDER=chutes
python cli/main.py --model uuid-here --prompt "test"
```

### Q: Can I use multiple providers simultaneously?

**A:** Yes, configure load balancing:

```yaml
provider_selection:
  strategy: "balanced"
  weights:
    openai: 0.5
    chutes: 0.5
```

### Q: How do I handle rate limits?

**A:** Configure rate limits and backoff:

```yaml
providers:
  openai:
    rate_limits:
      requests_per_minute: 3000
    backoff_strategy: "exponential"
```

### Q: What's the difference between quick_think and deep_think models?

**A:** 
- **quick_think**: Faster, cheaper models for simple tasks
- **deep_think**: More capable models for complex analysis

### Q: How do I monitor costs?

**A:** Enable cost tracking:

```yaml
monitoring:
  track_costs: true
  cost_alerts:
    daily_limit: 100.0
```

### Q: Can I use custom model endpoints?

**A:** Yes, specify custom base URLs:

```yaml
providers:
  openai:
    base_url: https://custom.openai.com/v1
```

### Q: How do I backup my configuration?

**A:** Backup environment files and configs:

```bash
# Backup .env file
cp .env .env.backup

# Backup YAML configs
cp -r config/ config.backup/

# Export environment variables
env | grep -E "(OPENAI|CHUTES)" > env_vars.txt
```

### Q: What if I lose my API key?

**A:** 
1. Immediately revoke the lost key in the provider's dashboard
2. Generate a new API key
3. Update your configuration
4. Consider implementing key rotation

### Q: How do I optimize for specific use cases?

**A:** Use scenario-based configurations:

```yaml
# For trading analysis
model_mappings:
  trading:
    quick: "gpt-3.5-turbo"
    deep: "aa5ff190-f995-5edf-9331-ea8fc5734f3e"

# For research
model_mappings:
  research:
    quick: "gpt-4"
    deep: "gpt-4-turbo"
```

## Conclusion

This configuration guide covers all aspects of setting up and managing the multi-provider LLM system. For additional support:

- Check the [Implementation Guide](provider-implementation-guide.md)
- Review the [Migration Guide](migration-guide.md)
- Consult the [Troubleshooting FAQ](troubleshooting-faq.md)
- Join our community forums for user discussions

Remember to:
- Keep API keys secure
- Monitor costs and performance
- Test configurations thoroughly
- Backup your settings regularly