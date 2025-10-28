# Chutes.ai Integration Roadmap

## Overview

This document outlines the three-level integration approach for Chutes.ai into the AlpacaTradingAgent system. Each level builds upon the previous one, maintaining backward compatibility and allowing incremental adoption.

---

## Level 1: Quick Start Configuration ✅ COMPLETED

**Time Estimate:** 30 minutes  
**Complexity:** Low  
**Risk:** None (zero code changes to existing system)

### What's Included
- **Configuration Files**
  - `.env.example`: Environment variable template
  - `config/llm_providers.yaml`: Provider definitions and models

- **Validation Tools**
  - `scripts/test_chutes_simple.py`: Test connectivity and basic functionality

- **Documentation**
  - `docs/LEVEL_1_QUICK_START.md`: Comprehensive implementation guide
  - `docs/CHUTES_QUICK_REFERENCE.txt`: Quick reference card

### Key Features
- ✅ 14 Chutes.ai models documented
- ✅ 4 OpenAI models configured
- ✅ Feature flags (cost tracking, health checks, fallback)
- ✅ Simple validation test
- ✅ Complete documentation

### How to Use
```bash
# Set up environment
cp .env.example .env
export CHUTES_API_KEY="your-key"
export OPENAI_API_KEY="your-key"

# Test connectivity
python scripts/test_chutes_simple.py
```

### Next Steps
Review the test output and proceed to Level 2 when ready.

---

## Level 2: Deep Integration 📋 READY (Not Yet Started)

**Time Estimate:** 1 hour  
**Complexity:** Medium  
**Risk:** Low (modular changes, backward compatible)

### What Will Be Done
1. **Modify TradingAgentsGraph**
   - Update `_create_llm()` method to use `get_llm()` factory
   - Add provider selection parameter
   - Enable environment variable detection

2. **Configuration Integration**
   - Load provider settings from `config/llm_providers.yaml`
   - Support provider override in initialization
   - Add provider selection validation

3. **Testing**
   - Integration tests with both providers
   - Provider fallback testing
   - Configuration override validation

### Expected Changes
- **Modified Files:** 2-3 (TradingAgentsGraph primarily)
- **New Files:** 1-2 (test files)
- **Lines of Code:** ~200-300
- **Breaking Changes:** None

### Code Example
```python
# After Level 2 implementation:
from tradingagents.graph import TradingAgentsGraph

# Create graph with Chutes provider
graph = TradingAgentsGraph(
    provider="chutes",
    model="deepseek-ai/DeepSeek-V3.1-turbo"
)

# Or use default OpenAI
graph = TradingAgentsGraph()
```

### Success Criteria
- [ ] TradingAgentsGraph accepts provider parameter
- [ ] Configuration loads from llm_providers.yaml
- [ ] Environment variables work correctly
- [ ] All existing code continues to work
- [ ] Integration tests pass

---

## Level 3: CLI & Web UI Enhancements 🔜 FUTURE

**Time Estimate:** 45 minutes  
**Complexity:** Low-Medium  
**Risk:** Low (UI enhancements only)

### What Will Be Done
1. **CLI Enhancement**
   - Add `--provider` argument to main CLI
   - Add `--model` argument to override model
   - Show provider status in CLI output

2. **Web UI Enhancement**
   - Add provider selector dropdown
   - Display available models based on provider
   - Show provider-specific settings
   - Cost tracking visualization

3. **User Documentation**
   - Add provider selection guide
   - Add cost tracking documentation
   - Add troubleshooting guide for providers

### Code Changes
- **Modified Files:** 3-4 (CLI main, WebUI components)
- **New Files:** 0-1 (provider guide)
- **Lines of Code:** ~300-400

### User Interface Example
```
CLI Usage:
$ python -m cli.main --symbol AAPL --provider chutes --model deepseek-ai/DeepSeek-V3.1-turbo

Web UI:
- Provider Selection: Dropdown (OpenAI / Chutes.ai)
- Model Selection: Dynamic based on provider
- Cost Tracking: Real-time cost display
```

### Success Criteria
- [ ] CLI accepts --provider argument
- [ ] Web UI has provider selector
- [ ] Models update based on provider
- [ ] All features work with both providers
- [ ] Documentation is complete

---

## Architecture Overview

### Current System (After Level 1)

```
┌──────────────────────────────────────┐
│   Application Code (Unchanged)       │
└────────────────┬─────────────────────┘
                 │
      ┌──────────▼───────────┐
      │  get_llm() Factory   │ ← Optional entry point
      │  (Ready to use)      │
      └──────────┬───────────┘
                 │
    ┌────────────┴──────────────┐
    │                           │
┌───▼────────────┐  ┌──────────▼──────┐
│ OpenAI Provider│  │ Chutes Provider │
│ (Default)      │  │ (Optional)      │
└────────────────┘  └─────────────────┘
```

### After Level 2 (Integrated)

```
┌──────────────────────────────────┐
│   TradingAgentsGraph             │
│   (Provider Aware)               │
└────────────────┬─────────────────┘
                 │
      ┌──────────▼─────────────┐
      │ get_llm() Factory      │
      │ (Automatic routing)    │
      └──────────┬─────────────┘
                 │
    ┌────────────┴──────────────┐
    │                           │
┌───▼────────────┐  ┌──────────▼──────┐
│ OpenAI Provider│  │ Chutes Provider │
│ (Default)      │  │ (Configured)    │
└────────────────┘  └─────────────────┘
```

### After Level 3 (Complete)

```
┌──────────────────────────────────┐
│   CLI / Web UI                   │
│   (Provider Selector)            │
└────────────────┬─────────────────┘
                 │
      ┌──────────▼──────────────┐
      │ TradingAgentsGraph      │
      │ (Provider Selection)    │
      └──────────┬──────────────┘
                 │
      ┌──────────▼─────────────┐
      │ get_llm() Factory      │
      │ (Automatic routing)    │
      └──────────┬─────────────┘
                 │
    ┌────────────┴──────────────┐
    │                           │
┌───▼────────────┐  ┌──────────▼──────┐
│ OpenAI Provider│  │ Chutes Provider │
│ (Full support) │  │ (Full support)  │
└────────────────┘  └─────────────────┘
```

---

## Implementation Status

### ✅ Completed (Level 1)

| Component | Status | Details |
|-----------|--------|---------|
| Provider System | ✅ | Modern abstraction layer with multiple providers |
| Configuration | ✅ | .env.example and llm_providers.yaml |
| Test Script | ✅ | Simple validation in scripts/test_chutes_simple.py |
| Documentation | ✅ | Comprehensive guides and quick reference |

### 📋 Ready to Start (Level 2)

| Component | Status | Details |
|-----------|--------|---------|
| TradingAgentsGraph | 📋 | Needs provider parameter support |
| Config Loading | 📋 | Needs integration with llm_providers.yaml |
| Testing | 📋 | Integration tests needed |

### 🔜 Future (Level 3)

| Component | Status | Details |
|-----------|--------|---------|
| CLI Enhancement | 🔜 | --provider argument needed |
| Web UI | 🔜 | Provider selector dropdown needed |
| Documentation | 🔜 | User guides needed |

---

## Quick Reference: Provider Models

### Chutes.ai Models Available

**Fast (~$0.0001/token)**
- `meta-llama/Llama-3.1-70B-Instruct`
- `mistralai/Mistral-Large`

**Balanced (~$0.0002/token)**
- `deepseek-ai/DeepSeek-V3.1-turbo`
- `qwen/QwQ-32B`

**Reasoning (~$0.0005/token)**
- `deepseek-ai/DeepSeek-V3`
- `deepseek-ai/DeepSeek-R1`

### OpenAI Models Available

- `gpt-4o`
- `gpt-4o-mini`
- `gpt-4-turbo`

See `config/llm_providers.yaml` for complete list and pricing.

---

## Getting Help

### Quick Start Issues
See `docs/CHUTES_QUICK_REFERENCE.txt` for troubleshooting.

### Technical Questions
Refer to `docs/LEVEL_1_QUICK_START.md` for architectural details.

### Configuration Help
Check `config/llm_providers.yaml` comments for all options.

---

## Future Considerations

### Phase 2 (After Level 3)
- Cost tracking and billing integration
- Provider performance metrics
- Advanced provider selection logic (cost optimization)
- Provider health monitoring

### Phase 3 (After Phase 2)
- Additional provider support (Claude, Gemini, etc.)
- Provider switching based on model requirements
- Cost-optimized model selection
- Advanced fallback strategies

---

## Timeline Summary

```
Today (Oct 28):    Level 1 ✅ COMPLETED
Next Session:      Level 2 📋 READY (1-2 hours)
Future:            Level 3 🔜 READY (2-3 hours after Level 2)
```

**Total Integration Time:** ~2.5-3 hours for all three levels

---

## Success Metrics

### Level 1
- ✅ Test script passes
- ✅ Configuration is clear and documented
- ✅ No breaking changes to existing code

### Level 2
- [ ] TradingAgentsGraph accepts provider parameter
- [ ] Integration tests pass
- [ ] Provider switching works smoothly
- [ ] Backward compatibility maintained

### Level 3
- [ ] CLI accepts provider selection
- [ ] Web UI has provider selector
- [ ] Cost tracking visible
- [ ] All features work for both providers

---

## Notes

- All changes maintain 100% backward compatibility
- OpenAI remains the default provider for safety
- Chutes.ai adoption is completely optional
- No existing code needs to be modified to work with Level 1
- Each level can be deployed independently

---

**Document Version:** 1.0  
**Last Updated:** October 28, 2025  
**Status:** Level 1 Complete, Levels 2-3 Ready for Implementation
