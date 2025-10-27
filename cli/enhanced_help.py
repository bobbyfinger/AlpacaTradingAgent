"""
Enhanced Help System for TradingAgents CLI.

This module provides comprehensive help documentation including
provider configuration, troubleshooting, and usage examples.
"""

from typing import Dict, List, Optional
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.markdown import Markdown
from rich.columns import Columns
from rich.text import Text
from rich import box
import json

console = Console()


class EnhancedHelpSystem:
    """Enhanced help system with comprehensive documentation."""
    
    def __init__(self):
        self.help_topics = {
            "providers": self._get_providers_help(),
            "configuration": self._get_configuration_help(),
            "troubleshooting": self._get_troubleshooting_help(),
            "examples": self._get_examples_help(),
            "chutes": self._get_chutes_specific_help(),
            "migration": self._get_migration_help()
        }
    
    def show_main_help(self):
        """Display main help overview."""
        help_text = """
# TradingAgents CLI - Enhanced Help System

## Available Help Topics

| Topic | Description |
|-------|-------------|
| **providers** | LLM provider configuration and management |
| **configuration** | System configuration and setup |
| **troubleshooting** | Common issues and solutions |
| **examples** | Usage examples and tutorials |
| **chutes** | Chutes.ai provider specific help |
| **migration** | Migrating from OpenAI to multi-provider |

## Quick Start Commands

```bash
# Configure Chutes.ai provider
python cli/main.py configure provider chutes --api-key YOUR_KEY

# Test provider connection
python cli/main.py test provider chutes

# Run trading analysis with Chutes
python cli/main.py analyze AAPL --provider chutes

# View available models
python cli/main.py models --provider chutes
```

## Getting Help

- Use `--help` with any command for detailed options
- Run `help <topic>` for topic-specific help
- Check the troubleshooting guide for common issues
        """
        
        console.print(Markdown(help_text))
    
    def show_topic_help(self, topic: str):
        """Display help for a specific topic."""
        if topic not in self.help_topics:
            console.print(f"[red]Unknown topic: {topic}[/red]")
            console.print("Available topics: " + ", ".join(self.help_topics.keys()))
            return
        
        help_content = self.help_topics[topic]
        console.print(Markdown(help_content))
    
    def _get_providers_help(self) -> str:
        """Get provider configuration help."""
        return """
# LLM Provider Configuration

## Supported Providers

### Chutes.ai (Recommended)
- **Models**: chutes-fast, chutes-quick, chutes-pro, chutes-ultra, chutes-max
- **Features**: Trading-optimized, fast response times, cost-effective
- **Best for**: Real-time trading analysis, quick decisions

### OpenAI
- **Models**: gpt-3.5-turbo, gpt-4, gpt-4-turbo
- **Features**: General purpose, strong reasoning capabilities
- **Best for**: Complex analysis, detailed research

## Provider Configuration

### Configure Chutes.ai
```bash
python cli/main.py configure provider chutes \\
  --api-key YOUR_CHUTES_API_KEY \\
  --base-url https://api.chutes.ai
```

### Configure OpenAI
```bash
python cli/main.py configure provider openai \\
  --api-key YOUR_OPENAI_API_KEY
```

### Environment Variables
```bash
export CHUTES_API_KEY="your-chutes-key"
export OPENAI_API_KEY="your-openai-key"
```

## Provider Selection

### Set Default Provider
```bash
python cli/main.py config set default_provider chutes
```

### Use Specific Provider for Analysis
```bash
python cli/main.py analyze AAPL --provider chutes
python cli/main.py analyze AAPL --provider openai
```

### Configure Fallback Provider
```bash
python cli/main.py config set fallback_provider openai
```

## Model Selection

### Quick Think Models (Fast)
- `chutes-fast`: Ultra-fast responses (< 1s)
- `chutes-quick`: Quick analysis (1-2s)
- `gpt-3.5-turbo`: Fast general purpose (2-3s)

### Deep Think Models (Detailed)
- `chutes-pro`: Professional analysis (2-4s)
- `chutes-ultra`: Ultra-detailed analysis (4-8s)
- `chutes-max`: Maximum depth analysis (8-15s)
- `gpt-4`: Complex reasoning (5-10s)

## Provider Comparison

| Feature | Chutes.ai | OpenAI |
|---------|-----------|--------|
| Trading Optimization | ✅ | ❌ |
| Response Speed | ⚡ Fast | 🐢 Slower |
| Cost Efficiency | 💰 Low | 💸 High |
| General Knowledge | 📚 Good | 📚 Excellent |
| API Reliability | 🟢 High | 🟢 High |
        """
    
    def _get_configuration_help(self) -> str:
        """Get configuration help."""
        return """
# System Configuration

## Configuration Files

### Primary Configuration
- **Location**: `config/llm_providers.yaml`
- **Format**: YAML
- **Purpose**: Provider settings and credentials

### Example Configuration
```yaml
providers:
  chutes:
    api_key: "${CHUTES_API_KEY}"
    base_url: "https://api.chutes.ai"
    models:
      quick_think: ["chutes-fast", "chutes-quick"]
      deep_think: ["chutes-pro", "chutes-ultra"]
  
  openai:
    api_key: "${OPENAI_API_KEY}"
    models:
      quick_think: ["gpt-3.5-turbo"]
      deep_think: ["gpt-4"]

default_provider: "chutes"
fallback_provider: "openai"

settings:
  timeout: 60
  max_retries: 3
  retry_delay: 1.0
```

## Configuration Commands

### View Current Configuration
```bash
python cli/main.py config show
```

### Set Configuration Values
```bash
python cli/main.py config set default_provider chutes
python cli/main.py config set timeout 60
python cli/main.py config set max_retries 3
```

### Reset Configuration
```bash
python cli/main.py config reset
```

## Environment Configuration

### Required Environment Variables
```bash
# Chutes.ai Configuration
export CHUTES_API_KEY="your-chutes-api-key"
export CHUTES_BASE_URL="https://api.chutes.ai"  # Optional

# OpenAI Configuration
export OPENAI_API_KEY="your-openai-api-key"

# Optional Settings
export TRADINGAGENTS_LOG_LEVEL="INFO"
export TRADINGAGENTS_CONFIG_DIR="/path/to/config"
```

### Configuration File Priority
1. Command line arguments (highest)
2. Environment variables
3. Configuration file
4. Default values (lowest)

## Advanced Configuration

### Custom Provider Settings
```yaml
providers:
  custom_provider:
    api_key: "${CUSTOM_API_KEY}"
    base_url: "https://api.custom.com"
    timeout: 30
    max_tokens: 4096
    temperature: 0.7
```

### Performance Tuning
```yaml
settings:
  # Request settings
  timeout: 60
  max_retries: 3
  retry_delay: 1.0
  
  # Model settings
  default_temperature: 0.3
  default_max_tokens: 2048
  
  # Caching
  enable_cache: true
  cache_ttl: 3600
```
        """
    
    def _get_troubleshooting_help(self) -> str:
        """Get troubleshooting help."""
        return """
# Troubleshooting Guide

## Common Issues

### Provider Connection Issues

#### Problem: "Failed to connect to provider"
**Symptoms**: Connection timeout, network errors
**Solutions**:
1. Check API key validity
2. Verify network connectivity
3. Confirm provider URL is correct
4. Check firewall/proxy settings

```bash
# Test connection
python cli/main.py test provider chutes

# Check API key
python cli/main.py config show | grep api_key
```

#### Problem: "Authentication failed"
**Symptoms**: 401 Unauthorized errors
**Solutions**:
1. Verify API key is correct
2. Check key hasn't expired
3. Ensure key has required permissions
4. Try regenerating API key

```bash
# Test with new key
python cli/main.py configure provider chutes --api-key NEW_KEY
```

### Performance Issues

#### Problem: Slow response times
**Symptoms**: Analysis takes > 30 seconds
**Solutions**:
1. Use faster models (chutes-fast, chutes-quick)
2. Reduce prompt complexity
3. Check network latency
4. Increase timeout settings

```bash
# Use faster model
python cli/main.py analyze AAPL --model chutes-fast

# Increase timeout
python cli/main.py config set timeout 120
```

#### Problem: Rate limiting
**Symptoms**: 429 Too Many Requests
**Solutions**:
1. Implement request throttling
2. Use multiple API keys
3. Choose higher-tier plan
4. Add retry logic

```bash
# Configure retries
python cli/main.py config set max_retries 5
python cli/main.py config set retry_delay 2.0
```

### Configuration Issues

#### Problem: "Provider not found"
**Symptoms**: Unknown provider errors
**Solutions**:
1. Check provider name spelling
2. Verify provider is configured
3. Check configuration file syntax
4. Restart application

```bash
# List available providers
python cli/main.py providers list

# Check configuration
python cli/main.py config validate
```

#### Problem: "Invalid configuration"
**Symptoms**: YAML parsing errors
**Solutions**:
1. Validate YAML syntax
2. Check indentation
3. Verify required fields
4. Use configuration validator

```bash
# Validate configuration
python cli/main.py config validate

# Show configuration with line numbers
python cli/main.py config show --verbose
```

## Debug Mode

### Enable Debug Logging
```bash
export TRADINGAGENTS_LOG_LEVEL=DEBUG
python cli/main.py analyze AAPL --debug
```

### Verbose Output
```bash
python cli/main.py analyze AAPL --verbose
```

### Network Diagnostics
```bash
python cli/main.py diagnose network
python cli/main.py diagnose provider chutes
```

## Error Codes

| Error Code | Description | Solution |
|------------|-------------|----------|
| 401 | Authentication failed | Check API key |
| 429 | Rate limit exceeded | Wait and retry |
| 500 | Server error | Try fallback provider |
| 503 | Service unavailable | Check provider status |
| 1001 | Configuration error | Validate config |
| 1002 | Network timeout | Check connection |

## Getting Help

### Collect Diagnostic Information
```bash
python cli/main.py diagnose all > diagnostics.txt
```

### Report Issues
Include:
1. Error message and code
2. Configuration (sanitized)
3. Diagnostic output
4. Steps to reproduce

### Community Support
- Check documentation
- Search existing issues
- Join community forums
- Contact support team
        """
    
    def _get_examples_help(self) -> str:
        """Get usage examples help."""
        return """
# Usage Examples and Tutorials

## Basic Usage

### Quick Market Analysis
```bash
# Analyze a stock with default provider
python cli/main.py analyze AAPL

# Use specific provider
python cli/main.py analyze AAPL --provider chutes

# Use specific model
python cli/main.py analyze AAPL --model chutes-pro
```

### Portfolio Analysis
```bash
# Analyze portfolio
python cli/main.py portfolio analyze

# Analyze with risk assessment
python cli/main.py portfolio analyze --risk-assessment

# Portfolio optimization
python cli/main.py portfolio optimize --risk-tolerance moderate
```

## Advanced Usage

### Custom Analysis
```bash
# Technical analysis only
python cli/main.py analyze AAPL --analysis-type technical

# Fundamental analysis only
python cli/main.py analyze AAPL --analysis-type fundamental

# Comprehensive analysis
python cli/main.py analyze AAPL --analysis-type all --depth detailed
```

### Batch Analysis
```bash
# Analyze multiple stocks
python cli/main.py analyze AAPL GOOGL MSFT --batch

# Analyze from file
python cli/main.py analyze --file stocks.txt

# Save results
python cli/main.py analyze AAPL --output results.json
```

## Real-time Trading

### Live Market Monitoring
```bash
# Start live monitoring
python cli/main.py monitor AAPL --interval 5m

# Set alerts
python cli/main.py monitor AAPL --alert-price 155 --alert-change 5%

# Automated trading (simulation)
python cli/main.py auto-trade AAPL --strategy momentum --simulation
```

### Risk Management
```bash
# Risk assessment
python cli/main.py risk assess --portfolio my_portfolio.json

# Set risk limits
python cli/main.py risk set-max-loss 0.02 --max-position 0.1

# Stress testing
python cli/main.py risk stress-test --scenario market_crash
```

## Configuration Examples

### Provider Setup
```bash
# Setup Chutes.ai
python cli/main.py configure provider chutes \\
  --api-key $CHUTES_API_KEY \\
  --base-url https://api.chutes.ai \\
  --default-model chutes-pro

# Setup OpenAI as fallback
python cli/main.py configure provider openai \\
  --api-key $OPENAI_API_KEY \\
  --fallback-for chutes
```

### Trading Strategy Setup
```bash
# Configure momentum strategy
python cli/main.py strategy create momentum \\
  --indicators rsi,macd \\
  --timeframe 1d \\
  --threshold 0.7

# Configure value investing strategy
python cli/main.py strategy create value \\
  --indicators pe,pb,roe \\
  --timeframe 1w \\
  --threshold 0.8
```

## Integration Examples

### API Integration
```python
from tradingagents import TradingAgents

# Initialize with Chutes.ai
agent = TradingAgents(provider="chutes", api_key="your-key")

# Quick analysis
result = agent.analyze("AAPL")
print(result.signal, result.confidence)

# Detailed analysis
result = agent.analyze("AAPL", depth="detailed")
print(result.reasoning, result.risk_score)
```

### Webhook Integration
```bash
# Setup webhook for alerts
python cli/main.py webhook create \\
  --url https://your-webhook.com/alerts \\
  --events signal_change,risk_alert

# Test webhook
python cli/main.py webhook test --event signal_change
```

## Automation Examples

### Scheduled Analysis
```bash
# Daily portfolio analysis
0 9 * * * /usr/bin/python /path/to/cli/main.py portfolio analyze

# Hourly market monitoring
0 * * * * /usr/bin/python /path/to/cli/main.py monitor SPY --interval 1h
```

### Script Integration
```bash
#!/bin/bash
# trading_script.sh

# Analyze top stocks
stocks=("AAPL" "GOOGL" "MSFT" "AMZN")

for stock in "${stocks[@]}"; do
    echo "Analyzing $stock..."
    python cli/main.py analyze "$stock" --provider chutes --output "${stock}_analysis.json"
done

# Generate summary report
python cli/main.py report generate --input *_analysis.json --output daily_report.html
```

## Performance Optimization

### Fast Analysis
```bash
# Use fastest model for quick checks
python cli/main.py analyze AAPL --model chutes-fast --quick

# Parallel processing
python cli/main.py analyze AAPL GOOGL MSFT --parallel --workers 4
```

### Cost Optimization
```bash
# Use cost-effective models
python cli/main.py analyze AAPL --model chutes-quick --cost-optimize

# Batch processing for efficiency
python cli/main.py analyze --file large_stock_list.txt --batch-size 10
```
        """
    
    def _get_chutes_specific_help(self) -> str:
        """Get Chutes.ai specific help."""
        return """
# Chutes.ai Provider Guide

## Overview

Chutes.ai is a trading-optimized LLM provider specifically designed for financial analysis and trading decisions.

## Key Features

### Trading Optimization
- **Market-aware**: Pre-trained on financial data
- **Real-time**: Optimized for fast trading decisions
- **Domain-specific**: Financial terminology and concepts
- **Risk-aware**: Built-in risk assessment capabilities

### Model Portfolio

#### Quick Think Models
- **chutes-fast**: Ultra-fast responses (< 1s)
  - Best for: Quick signals, real-time decisions
  - Max tokens: 2,048
  - Cost: $0.0001 per 1K tokens

- **chutes-quick**: Quick analysis (1-2s)
  - Best for: Rapid technical analysis
  - Max tokens: 4,096
  - Cost: $0.0002 per 1K tokens

- **chutes-trading**: Trading-optimized (1-3s)
  - Best for: Trading signals, position sizing
  - Max tokens: 4,096
  - Cost: $0.0003 per 1K tokens

#### Deep Think Models
- **chutes-pro**: Professional analysis (2-4s)
  - Best for: Comprehensive market analysis
  - Max tokens: 8,192
  - Cost: $0.001 per 1K tokens

- **chutes-ultra**: Ultra-detailed analysis (4-8s)
  - Best for: Deep research, risk assessment
  - Max tokens: 16,384
  - Cost: $0.002 per 1K tokens

- **chutes-max**: Maximum depth analysis (8-15s)
  - Best for: Complex strategies, portfolio optimization
  - Max tokens: 32,768
  - Cost: $0.004 per 1K tokens

## Getting Started

### 1. Sign Up for Chutes.ai
```bash
# Visit https://chutes.ai to register
# Get your API key from the dashboard
```

### 2. Configure Provider
```bash
python cli/main.py configure provider chutes \\
  --api-key YOUR_CHUTES_API_KEY \\
  --base-url https://api.chutes.ai
```

### 3. Test Connection
```bash
python cli/main.py test provider chutes
```

### 4. Start Analysis
```bash
python cli/main.py analyze AAPL --provider chutes
```

## Model Selection Guide

### For Day Trading
```bash
# Use fastest models for quick decisions
python cli/main.py analyze AAPL --model chutes-fast --timeframe 1m
python cli/main.py analyze AAPL --model chutes-quick --timeframe 5m
```

### For Swing Trading
```bash
# Use balanced models for swing analysis
python cli/main.py analyze AAPL --model chutes-trading --timeframe 1h
python cli/main.py analyze AAPL --model chutes-pro --timeframe 4h
```

### For Position Trading
```bash
# Use deep models for thorough analysis
python cli/main.py analyze AAPL --model chutes-ultra --timeframe 1d
python cli/main.py analyze AAPL --model chutes-max --timeframe 1w
```

## Advanced Features

### Custom Prompts
```bash
# Use custom trading prompts
python cli/main.py analyze AAPL \\
  --prompt "Analyze for momentum trading setup" \\
  --model chutes-pro
```

### Risk Analysis
```bash
# Comprehensive risk assessment
python cli/main.py risk assess AAPL \\
  --provider chutes \\
  --model chutes-ultra \\
  --scenarios market_crash,volatility_spike
```

### Portfolio Optimization
```bash
# AI-powered portfolio optimization
python cli/main.py portfolio optimize \\
  --provider chutes \\
  --model chutes-max \\
  --risk-tolerance moderate \\
  --optimization-target sharpe_ratio
```

## Performance Tips

### Speed Optimization
1. Use `chutes-fast` for real-time decisions
2. Use `chutes-quick` for quick technical analysis
3. Enable caching for repeated queries
4. Use batch processing for multiple stocks

### Cost Optimization
1. Use `chutes-quick` for routine analysis
2. Use `chutes-pro` for important decisions
3. Reserve `chutes-ultra` and `chutes-max` for critical analysis
4. Monitor token usage and costs

### Quality Optimization
1. Use `chutes-pro` for balanced analysis
2. Use `chutes-ultra` for detailed research
3. Use `chutes-max` for complex strategies
4. Combine multiple models for comprehensive analysis

## Troubleshooting

### Common Issues

#### Slow Response Times
```bash
# Check model selection
python cli/main.py models --provider chutes

# Use faster model
python cli/main.py analyze AAPL --model chutes-fast

# Check network latency
python cli/main.py diagnose network
```

#### API Rate Limits
```bash
# Check current usage
python cli/main.py usage --provider chutes

# Implement rate limiting
python cli/main.py config set rate_limit 10

# Use fallback provider
python cli/main.py config set fallback_provider openai
```

#### Authentication Issues
```bash
# Verify API key
python cli/main.py test provider chutes

# Reconfigure with new key
python cli/main.py configure provider chutes --api-key NEW_KEY

# Check environment variables
echo $CHUTES_API_KEY
```

## Best Practices

### Model Selection
- **Real-time trading**: chutes-fast, chutes-quick
- **Technical analysis**: chutes-trading, chutes-pro
- **Fundamental analysis**: chutes-pro, chutes-ultra
- **Risk management**: chutes-ultra, chutes-max
- **Portfolio optimization**: chutes-max

### Prompt Engineering
- Be specific about trading timeframe
- Include relevant market context
- Specify desired output format
- Ask for confidence levels

### Cost Management
- Monitor token usage regularly
- Use appropriate models for tasks
- Implement caching strategies
- Set usage limits and alerts

## Integration Examples

### Python SDK
```python
from tradingagents.providers.chutes_provider import ChutesProvider

# Initialize provider
provider = ChutesProvider({
    "api_key": "your-chutes-key",
    "base_url": "https://api.chutes.ai"
})

# Quick trading signal
response = provider.invoke("chutes-fast", "Analyze AAPL for day trade")
print(response.content)

# Deep analysis
response = provider.invoke("chutes-ultra", 
    "Comprehensive analysis of AAPL with risk assessment")
print(response.content)
```

### REST API
```bash
# Direct API calls
curl -X POST "https://api.chutes.ai/v1/chat/completions" \\
  -H "Authorization: Bearer YOUR_API_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "chutes-pro",
    "messages": [{"role": "user", "content": "Analyze AAPL"}],
    "temperature": 0.3
  }'
```
        """
    
    def _get_migration_help(self) -> str:
        """Get migration help."""
        return """
# Migration Guide: OpenAI to Multi-Provider

## Overview

This guide helps you migrate from an OpenAI-only setup to a multi-provider system with Chutes.ai as the primary provider.

## Migration Benefits

### Why Migrate to Chutes.ai?
- **Trading Optimization**: Purpose-built for financial analysis
- **Cost Efficiency**: Up to 80% cost savings
- **Speed**: 3-5x faster response times
- **Reliability**: Built-in fallback mechanisms
- **Specialization**: Financial domain expertise

### Keep OpenAI as Fallback
- **Redundancy**: Ensure continuous operation
- **Comparison**: Validate Chutes.ai results
- **Compatibility**: Maintain existing workflows
- **Flexibility**: Choose best provider per task

## Pre-Migration Checklist

### Current Setup Assessment
```bash
# Check current configuration
python cli/main.py config show

# Test OpenAI connection
python cli/main.py test provider openai

# Backup current configuration
cp config/llm_providers.yaml config/llm_providers.yaml.backup
```

### Requirements Verification
- [ ] Chutes.ai API key obtained
- [ ] Network access to api.chutes.ai
- [ ] Current OpenAI setup working
- [ ] Configuration backed up
- [ ] Test environment ready

## Step-by-Step Migration

### Step 1: Sign Up for Chutes.ai
```bash
# Register at https://chutes.ai
# Get API key from dashboard
# Note your account limits and pricing
```

### Step 2: Configure Chutes.ai
```bash
# Add Chutes.ai provider
python cli/main.py configure provider chutes \\
  --api-key YOUR_CHUTES_API_KEY \\
  --base-url https://api.chutes.ai

# Test connection
python cli/main.py test provider chutes
```

### Step 3: Update Configuration
```bash
# Set Chutes.ai as default
python cli/main.py config set default_provider chutes

# Set OpenAI as fallback
python cli/main.py config set fallback_provider openai

# Verify configuration
python cli/main.py config show
```

### Step 4: Test Migration
```bash
# Test with Chutes.ai
python cli/main.py analyze AAPL --provider chutes

# Test fallback mechanism
python cli/main.py analyze AAPL --provider invalid_name

# Compare results
python cli/main.py analyze AAPL --provider chutes > chutes_result.txt
python cli/main.py analyze AAPL --provider openai > openai_result.txt
diff chutes_result.txt openai_result.txt
```

### Step 5: Update Workflows

#### CLI Scripts
```bash
# Before
python cli/main.py analyze AAPL --provider openai

# After (uses default Chutes.ai)
python cli/main.py analyze AAPL

# Explicit provider selection
python cli/main.py analyze AAPL --provider chutes
python cli/main.py analyze AAPL --provider openai  # Fallback
```

#### Python Code
```python
# Before
from tradingagents import TradingAgents
agent = TradingAgents(provider="openai", api_key="openai-key")

# After
agent = TradingAgents(provider="chutes", api_key="chutes-key")
# Or with fallback
agent = TradingAgents(
    provider="chutes", 
    fallback_provider="openai",
    api_keys={"chutes": "chutes-key", "openai": "openai-key"}
)
```

## Configuration Examples

### Multi-Provider Setup
```yaml
providers:
  chutes:
    api_key: "${CHUTES_API_KEY}"
    base_url: "https://api.chutes.ai"
    models:
      quick_think: ["chutes-fast", "chutes-quick"]
      deep_think: ["chutes-pro", "chutes-ultra"]
    priority: 1  # Primary provider
  
  openai:
    api_key: "${OPENAI_API_KEY}"
    models:
      quick_think: ["gpt-3.5-turbo"]
      deep_think: ["gpt-4"]
    priority: 2  # Fallback provider

default_provider: "chutes"
fallback_provider: "openai"

# Fallback behavior
fallback_settings:
  enable_auto_fallback: true
  max_retries: 2
  retry_delay: 1.0
  fallback_triggers:
    - connection_error
    - timeout
    - rate_limit
```

### Task-Based Provider Selection
```yaml
task_routing:
  # Use Chutes.ai for trading tasks
  trading_analysis:
    provider: "chutes"
    model: "chutes-pro"
  
  # Use OpenAI for general tasks
  general_research:
    provider: "openai"
    model: "gpt-4"
  
  # Use fastest model for real-time
  real_time_signals:
    provider: "chutes"
    model: "chutes-fast"
  
  # Use best model for critical decisions
  risk_assessment:
    provider: "chutes"
    model: "chutes-ultra"
    fallback_provider: "openai"
    fallback_model: "gpt-4"
```

## Validation and Testing

### Functional Testing
```bash
# Test all providers
python cli/main.py test all-providers

# Test specific scenarios
python cli/main.py analyze AAPL --scenario bull_market
python cli/main.py analyze AAPL --scenario bear_market
python cli/main.py analyze AAPL --scenario high_volatility

# Performance testing
python cli/main.py benchmark --providers chutes,openai --iterations 10
```

### Accuracy Validation
```bash
# Compare analysis quality
python cli/main.py compare-providers \\
  --providers chutes,openai \\
  --symbols AAPL,GOOGL,MSFT \\
  --metrics accuracy,speed,cost

# Backtesting with different providers
python cli/main.py backtest \\
  --provider chutes \\
  --strategy momentum \\
  --period 1y

python cli/main.py backtest \\
  --provider openai \\
  --strategy momentum \\
  --period 1y
```

## Rollback Plan

### If Migration Fails
```bash
# Restore OpenAI as default
python cli/main.py config set default_provider openai

# Remove Chutes.ai configuration
python cli/main.py config remove provider chutes

# Restore backup configuration
cp config/llm_providers.yaml.backup config/llm_providers.yaml

# Verify rollback
python cli/main.py config show
python cli/main.py test provider openai
```

### Gradual Migration Approach
```bash
# Phase 1: Add Chutes.ai as secondary
python cli/main.py configure provider chutes --api-key KEY

# Phase 2: Test specific tasks with Chutes.ai
python cli/main.py analyze AAPL --provider chutes --task technical_analysis

# Phase 3: Set as default for specific tasks
python cli/main.py config set task.default_provider.trading chutes

# Phase 4: Full migration
python cli/main.py config set default_provider chutes
```

## Post-Migration Optimization

### Performance Tuning
```bash
# Optimize model selection
python cli/main.py optimize models --provider chutes

# Tune timeout settings
python cli/main.py config set timeout 30  # Chutes.ai is faster

# Adjust retry logic
python cli/main.py config set max_retries 2  # More reliable
```

### Cost Monitoring
```bash
# Monitor usage costs
python cli/main.py usage --provider chutes --period 7d

# Set cost alerts
python cli/main.py alerts create --type cost --threshold 100

# Cost optimization recommendations
python cli/main.py optimize costs --provider chutes
```

### Quality Assurance
```bash
# Regular quality checks
python cli/main.py quality check --provider chutes

# Compare with OpenAI periodically
python cli/main.py compare-providers chutes openai --period 1d

# Update models based on performance
python cli/main.py models update --provider chutes --auto-tune
```

## Troubleshooting Migration Issues

### Common Problems

#### Authentication Issues
```bash
# Verify Chutes.ai credentials
python cli/main.py test provider chutes

# Check API key format
python cli/main.py config show | grep chutes

# Re-authenticate
python cli/main.py configure provider chutes --reauth
```

#### Performance Issues
```bash
# Compare response times
python cli/main.py benchmark --providers chutes,openai

# Check network connectivity
python cli/main.py diagnose network --target api.chutes.ai

# Optimize settings
python cli/main.py optimize performance --provider chutes
```

#### Quality Concerns
```bash
# Compare analysis results
python cli/main.py compare-analysis chutes openai --symbol AAPL

# Adjust model parameters
python cli/main.py config set chutes.temperature 0.3
python cli/main.py config set chutes.max_tokens 2048

# Fine-tune prompts
python cli/main.py prompts optimize --provider chutes
```

## Support and Resources

### Documentation
- [Chutes.ai API Documentation](https://docs.chutes.ai)
- [Migration Best Practices](https://docs.chutes.ai/migration)
- [Trading Optimization Guide](https://docs.chutes.ai/trading)

### Community Support
- [TradingAgents Community](https://community.tradingagents.ai)
- [Chutes.ai Forums](https://forums.chutes.ai)
- [Migration Discussions](https://github.com/tradingagents/migration)

### Professional Services
- Migration consulting
- Custom integration
- Performance optimization
- Training and support

## Success Metrics

### Migration Success Indicators
- ✅ All tests passing with Chutes.ai
- ✅ Response times improved by >50%
- ✅ Costs reduced by >30%
- ✅ Analysis quality maintained or improved
- ✅ Fallback mechanism working correctly
- ✅ User adoption >80%

### Ongoing Monitoring
- Weekly performance reports
- Monthly cost analysis
- Quarterly quality reviews
- Annual provider evaluation
        """


# Global help system instance
help_system = EnhancedHelpSystem()


def show_help(topic: Optional[str] = None):
    """Show help for a specific topic or main help."""
    if topic:
        help_system.show_topic_help(topic)
    else:
        help_system.show_main_help()


def list_help_topics():
    """List all available help topics."""
    topics = list(help_system.help_topics.keys())
    console.print("Available help topics:")
    for topic in topics:
        console.print(f"  • {topic}")
    console.print("\nUse 'help <topic>' for detailed information.")