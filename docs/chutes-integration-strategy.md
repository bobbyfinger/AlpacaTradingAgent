# Chutes.ai Integration Strategy Document

## Executive Summary

This document provides the comprehensive integration strategy for adding Chutes.ai as an LLM provider to the AlpacaTradingAgent system. Based on detailed architecture analysis, this integration requires creating a new provider abstraction layer since the current system uses OpenAI directly throughout the codebase.

## Architecture Analysis Findings

### Current LLM Integration Pattern

**Key Discovery**: AlpacaTradingAgent does **NOT** use a provider pattern - it integrates OpenAI directly throughout agent files.

#### Direct OpenAI Usage Locations:

1. **Agent Files** - Direct OpenAI client imports:
   - `tradingagents/agents/trader/trader.py`
   - `tradingagents/agents/utils/memory.py` (embeddings)
   - `tradingagents/agents/risk_mgmt/aggresive_debator.py`
   - All other agent files (similar pattern)

2. **Configuration Management**:
   - `tradingagents/dataflows/config.py` - Uses `get_api_key()` for environment variables
   - No provider abstraction - direct API key management

3. **Interface Layer**:
   - `tradingagents/dataflows/interface.py` - Unified data interface, but not for LLM providers
   - Focuses on data sources (Yahoo Finance, Reddit, news, etc.)

### CLI Integration Points

**File**: `cli/main.py` & `cli/utils.py`

#### Model Selection Implementation:
- **Shallow Thinking Models**: Lines 129-137 in `cli/utils.py`
  - Hardcoded list of 7 OpenAI models (gpt-5-nano through gpt-4o-mini)
- **Deep Thinking Models**: Lines 168-180 in `cli/utils.py`  
  - Hardcoded list of 11 OpenAI models (gpt-5 through o1)

#### Configuration Flow:
```python
# From cli/main.py lines 677-678
config["quick_think_llm"] = selections["shallow_thinker"]
config["deep_think_llm"] = selections["deep_thinker"]
```

### Web UI Integration Points

**File**: `webui/components/config_panel.py`

#### Model Dropdown Implementation:
- **Quick Thinker Models**: Lines 160-176
  - Hardcoded list of 11 OpenAI models
- **Deep Thinker Models**: Lines 178-195  
  - Same 11 OpenAI models

#### Configuration Binding:
```python
# Both dropdowns bind to these IDs
id="quick-llm"  # Quick thinker
id="deep-llm"   # Deep thinker
```

### Risk Management Integration

**File**: `tradingagents/agents/risk_mgmt/aggresive_debator.py`

#### LLM Usage Pattern:
- Line 89: `response = llm.invoke(prompt)`
- Direct LLM invocation without provider abstraction
- Consistent pattern across all risk management agents

## Integration Strategy

### Phase 1: Provider Abstraction Layer

**Objective**: Create a unified provider interface to abstract LLM interactions.

#### 1.1 Core Provider Interface
```python
# New file: tradingagents/providers/base.py
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class LLMProvider(ABC):
    @abstractmethod
    def get_models(self) -> Dict[str, Any]:
        """Return available models for this provider"""
        pass
    
    @abstractmethod
    def invoke(self, model: str, prompt: str, **kwargs) -> str:
        """Invoke the LLM with given prompt"""
        pass
    
    @abstractmethod
    def get_embedding(self, text: str) -> list:
        """Get embedding for text"""
        pass
    
    @abstractmethod
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate provider configuration"""
        pass
```

#### 1.2 OpenAI Provider Implementation
```python
# New file: tradingagents/providers/openai_provider.py
from .base import LLMProvider
import openai

class OpenAIProvider(LLMProvider):
    def __init__(self, api_key: str):
        self.client = openai.OpenAI(api_key=api_key)
    
    def get_models(self) -> Dict[str, Any]:
        return {
            "quick_think": [
                "gpt-5-nano", "gpt-5-mini", "gpt-4.1", 
                "gpt-4.1-mini", "gpt-4.1-nano", "gpt-4o", "gpt-4o-mini"
            ],
            "deep_think": [
                "gpt-5", "gpt-5-mini", "gpt-5-nano", "gpt-4.1",
                "gpt-4.1-mini", "gpt-4.1-nano", "gpt-4o", 
                "gpt-4o-mini", "o4-mini", "o3-mini", "o3", "o1"
            ]
        }
    
    def invoke(self, model: str, prompt: str, **kwargs) -> str:
        response = self.client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            **kwargs
        )
        return response.choices[0].message.content
```

#### 1.3 Chutes.ai Provider Implementation
```python
# New file: tradingagents/providers/chutes_provider.py
from .base import LLMProvider
import requests

class ChutesProvider(LLMProvider):
    def __init__(self, api_key: str, base_url: str = "https://api.chutes.ai"):
        self.api_key = api_key
        self.base_url = base_url
    
    def get_models(self) -> Dict[str, Any]:
        # Fetch from Chutes.ai API or define known models
        return {
            "quick_think": ["chutes-fast", "chutes-quick", "chutes-turbo"],
            "deep_think": ["chutes-pro", "chutes-ultra", "chutes-max"]
        }
    
    def invoke(self, model: str, prompt: str, **kwargs) -> str:
        headers = {"Authorization": f"Bearer {self.api_key}"}
        data = {
            "model": model,
            "prompt": prompt,
            **kwargs
        }
        response = requests.post(f"{self.base_url}/v1/completions", 
                               headers=headers, json=data)
        response.raise_for_status()
        return response.json()["choices"][0]["text"]
```

### Phase 2: Provider Registry and Configuration

#### 2.1 Provider Registry
```python
# New file: tradingagents/providers/registry.py
from typing import Dict, Type
from .base import LLMProvider
from .openai_provider import OpenAIProvider
from .chutes_provider import ChutesProvider

class ProviderRegistry:
    _providers: Dict[str, Type[LLMProvider]] = {
        "openai": OpenAIProvider,
        "chutes": ChutesProvider,
    }
    
    @classmethod
    def register_provider(cls, name: str, provider_class: Type[LLMProvider]):
        cls._providers[name] = provider_class
    
    @classmethod
    def get_provider(cls, name: str) -> Type[LLMProvider]:
        if name not in cls._providers:
            raise ValueError(f"Unknown provider: {name}")
        return cls._providers[name]
    
    @classmethod
    def list_providers(cls) -> list:
        return list(cls._providers.keys())
```

#### 2.2 Enhanced Configuration
```python
# Enhanced: tradingagents/dataflows/config.py
import os
from typing import Dict, Any, Optional
from ..providers.registry import ProviderRegistry

class LLMConfig:
    def __init__(self):
        self.default_provider = os.getenv("LLM_PROVIDER", "openai")
        self.provider_configs = {
            "openai": {
                "api_key": os.getenv("OPENAI_API_KEY"),
                "base_url": os.getenv("OPENAI_BASE_URL"),
            },
            "chutes": {
                "api_key": os.getenv("CHUTES_API_KEY"),
                "base_url": os.getenv("CHUTES_BASE_URL", "https://api.chutes.ai"),
            }
        }
    
    def get_provider_instance(self, provider_name: Optional[str] = None):
        provider_name = provider_name or self.default_provider
        provider_class = ProviderRegistry.get_provider(provider_name)
        config = self.provider_configs.get(provider_name, {})
        return provider_class(**config)
    
    def get_available_models(self, provider_name: Optional[str] = None):
        provider = self.get_provider_instance(provider_name)
        return provider.get_models()
```

### Phase 3: Agent Refactoring

#### 3.1 Agent Base Class Enhancement
```python
# Enhanced: tradingagents/agents/utils/agent_base.py
from typing import Dict, Any, Optional
from ...dataflows.config import LLMConfig

class BaseAgent:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.llm_config = LLMConfig()
        self.provider_name = config.get("provider", "openai")
        self.model = config.get("model", "gpt-4")
        
    def get_llm(self):
        """Get LLM instance from configured provider"""
        provider = self.llm_config.get_provider_instance(self.provider_name)
        return provider
    
    def invoke_llm(self, prompt: str, **kwargs) -> str:
        """Invoke LLM with provider abstraction"""
        llm = self.get_llm()
        return llm.invoke(self.model, prompt, **kwargs)
```

#### 3.2 Agent Migration Pattern
```python
# Before: tradingagents/agents/trader/trader.py
import openai
# ... direct openai usage
response = openai.ChatCompletion.create(...)

# After: tradingagents/agents/trader/trader.py  
from ..utils.agent_base import BaseAgent

class TraderAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        
    def analyze(self, prompt: str) -> str:
        return self.invoke_llm(prompt)
```

### Phase 4: UI Integration Updates

#### 4.1 CLI Model Selection Enhancement
```python
# Enhanced: cli/utils.py
from tradingagents.dataflows.config import LLMConfig

def get_available_models():
    """Get models from all configured providers"""
    llm_config = LLMConfig()
    models = {}
    
    for provider_name in llm_config.provider_configs.keys():
        try:
            provider_models = llm_config.get_available_models(provider_name)
            models[provider_name] = provider_models
        except Exception as e:
            print(f"Warning: Could not load models from {provider_name}: {e}")
    
    return models

def select_shallow_thinking_agent():
    """Enhanced model selection with provider support"""
    models = get_available_models()
    
    # Build choices with provider prefixes
    choices = []
    for provider, model_list in models.items():
        for model in model_list.get("quick_think", []):
            display_name = f"{provider.upper()} - {model}"
            choices.append(questionary.Choice(display_name, value=f"{provider}:{model}"))
    
    # ... rest of selection logic
```

#### 4.2 Web UI Model Dropdown Enhancement
```python
# Enhanced: webui/components/config_panel.py
from tradingagents.dataflows.config import LLMConfig

def create_model_dropdown(dropdown_id: str, model_type: str):
    """Create model dropdown with provider support"""
    llm_config = LLMConfig()
    models = get_available_models()
    
    options = []
    for provider, model_list in models.items():
        for model in model_list.get(model_type, []):
            options.append({
                "label": f"{provider.upper()} - {model}",
                "value": f"{provider}:{model}"
            })
    
    return dbc.Select(
        id=dropdown_id,
        options=options,
        value="openai:gpt-5-nano",  # Default
        className="mb-2"
    )
```

### Phase 5: Configuration Management

#### 5.1 Environment Variables
```bash
# New environment variables for Chutes.ai
CHUTES_API_KEY=your_chutes_api_key
CHUTES_BASE_URL=https://api.chutes.ai

# Provider selection
LLM_PROVIDER=openai  # or "chutes"

# Model selection (optional overrides)
QUICK_THINK_MODEL=openai:gpt-5-nano
DEEP_THINK_MODEL=openai:gpt-5
```

#### 5.2 Configuration File Support
```yaml
# New file: config/llm_providers.yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    base_url: ${OPENAI_BASE_URL}
    models:
      quick_think: ["gpt-5-nano", "gpt-5-mini", "gpt-4.1"]
      deep_think: ["gpt-5", "gpt-5-mini", "gpt-4.1", "o1"]
  
  chutes:
    api_key: ${CHUTES_API_KEY}
    base_url: ${CHUTES_BASE_URL}
    models:
      quick_think: ["chutes-fast", "chutes-quick", "chutes-turbo"]
      deep_think: ["chutes-pro", "chutes-ultra", "chutes-max"]

default_provider: openai
default_models:
  quick_think: "openai:gpt-5-nano"
  deep_think: "openai:gpt-5"
```

## Implementation Roadmap

### Sprint 1: Foundation (Week 1-2)
- [ ] Create provider abstraction layer
- [ ] Implement OpenAI provider
- [ ] Implement Chutes.ai provider
- [ ] Create provider registry
- [ ] Enhance configuration management

### Sprint 2: Agent Migration (Week 3-4)
- [ ] Refactor base agent class
- [ ] Migrate trader agent
- [ ] Migrate risk management agents
- [ ] Migrate analyst agents
- [ ] Update memory/embeddings handling

### Sprint 3: UI Integration (Week 5-6)
- [ ] Update CLI model selection
- [ ] Update Web UI dropdowns
- [ ] Add provider selection UI
- [ ] Implement model validation
- [ ] Add error handling

### Sprint 4: Testing & Documentation (Week 7-8)
- [ ] Unit tests for providers
- [ ] Integration tests for agents
- [ ] End-to-end testing
- [ ] Documentation updates
- [ ] Migration guide

## Risk Mitigation

### Technical Risks
1. **Breaking Changes**: Minimize by maintaining backward compatibility
2. **Performance Overhead**: Profile provider abstraction layer
3. **API Compatibility**: Thorough testing of Chutes.ai integration

### Migration Risks
1. **Agent Downtime**: Gradual migration with fallback mechanisms
2. **Configuration Complexity**: Clear documentation and validation
3. **User Experience**: Seamless UI transitions

## Success Metrics

### Technical Metrics
- [ ] 100% agent migration to provider pattern
- [ ] <5% performance overhead from abstraction
- [ ] Zero breaking changes for existing OpenAI users

### User Experience Metrics
- [ ] Seamless model selection across providers
- [ ] Clear error messages for configuration issues
- [ ] Intuitive provider switching in UI

## Conclusion

The Chutes.ai integration requires creating a provider abstraction layer from scratch since AlpacaTradingAgent currently uses OpenAI directly. This is a significant architectural enhancement that will provide long-term benefits for provider flexibility and maintainability.

The proposed strategy ensures:
- **Backward Compatibility**: Existing OpenAI functionality preserved
- **Extensibility**: Easy addition of future providers
- **Performance**: Minimal overhead from abstraction
- **User Experience**: Seamless integration across CLI and Web UI

This integration positions AlpacaTradingAgent for future growth and provider diversity while maintaining its current reliability and performance characteristics.