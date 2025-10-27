# Chutes.ai LLM Provider Integration Product Requirements Document (PRD)

**Author:** tom
**Date:** 2025-10-26
**Project Level:** 3
**Target Scale:** 15-40 stories (Complex brownfield integration)

---

## Goals and Background Context

### Goals

1. **Enable Chutes.ai Provider Selection** - Users can select and use Chutes.ai models (UUID-identified) via CLI and Web UI for all trading analysis workflows

2. **Maintain 100% Backward Compatibility** - All existing providers (OpenAI, Anthropic), workflows, and user interfaces continue functioning identically with zero regression

3. **Validate Provider Extensibility** - Prove that AlpacaTradingAgent's provider architecture can accommodate new LLM vendors following established patterns without architectural changes

4. **Protect Critical Modules** - Ensure OpenAI embeddings and risk analysis modules remain isolated and fully functional throughout and after integration

5. **Establish Integration Pattern** - Document clear, reusable provider integration pattern for future community contributions (Google PaLM, Cohere, local LLMs)

### Background Context

AlpacaTradingAgent is a production-ready multi-agent LLM trading system that uses 10 specialized AI agents (5 analysts + 2 researchers + 1 trader + 2 managers) to analyze markets and execute trades via Alpaca API. The system currently integrates with OpenAI and Anthropic as LLM providers through LangChain.

**Current Landscape:**
- Multi-agent architecture relies heavily on LLM quality and cost-efficiency
- Users are locked into existing provider pricing and model limitations
- Emerging specialized LLM providers (like Chutes.ai) offer potential benefits: cost optimization, specialized financial models, vendor diversification
- No extensible mechanism exists to add new providers without significant code changes

**Why Now:**
- Chutes.ai represents a new class of LLM providers with UUID-based model identification
- Validating provider extensibility early establishes architectural patterns before technical debt accumulates
- User demand for LLM flexibility is increasing as the market diversifies
- Integration serves as proof-of-concept for future community-contributed providers

**Key Insights from Discovery:**
- Comprehensive codebase documentation completed (2025-10-26 via `document-project` workflow)
- Existing provider pattern identified but not fully documented
- Critical isolation requirements discovered: OpenAI embeddings MUST remain untouched
- Risk analysis module compatibility needs validation with new providers

---

## Requirements

### Functional Requirements

**Provider Implementation**

- **FR001**: ChutesProvider class implements standard provider interface with `__init__(api_key)`, `get_models()`, and `chat_completion(model_id, messages, **kwargs)` methods
- **FR002**: ChutesProvider initializes with CHUTES_API_KEY loaded from configuration system
- **FR003**: `get_models()` queries Chutes.ai API and returns list of available Chutes with UUID identifiers
- **FR004**: `chat_completion()` sends chat completion requests to specified Chute UUID and returns responses in format compatible with existing code
- **FR005**: ChutesProvider handles errors gracefully: invalid API key, model not found, network failures, API rate limits

**Configuration Management**

- **FR006**: Configuration system loads CHUTES_API_KEY from `.env` file using existing config architecture
- **FR007**: `.env.example` updated with CHUTES_API_KEY placeholder and documentation
- **FR008**: Application starts successfully with or without CHUTES_API_KEY present (graceful degradation)
- **FR009**: Clear error messages displayed when CHUTES_API_KEY missing or invalid

**CLI Integration**

- **FR010**: CLI accepts Chutes model selection via `--model <chute_uuid>` argument (e.g., `--model aa5ff190-f995-5edf-9331-ea8fc5734f3e`)
- **FR011**: CLI alternatively accepts `--provider chutes --model <uuid>` syntax for explicit provider selection
- **FR012**: CLI routing logic determines provider from model ID format or explicit provider flag
- **FR013**: CLI displays clear error messages when Chutes model UUID not found or API unavailable
- **FR014**: All existing CLI commands and arguments continue working identically (backward compatibility)

**Web UI Integration**

- **FR015**: Model listing endpoint extended to call `ChutesProvider.get_models()` and include results in JSON response
- **FR016**: Model dropdown displays Chutes models grouped by provider (e.g., "Chutes.ai - [UUID or Name]")
- **FR017**: User can select Chutes model from dropdown and initiate analysis
- **FR018**: Web UI displays appropriate error messages when Chutes API unavailable or model fails
- **FR019**: All existing Web UI model selections continue working identically (backward compatibility)

**Critical Module Isolation**

- **FR020**: OpenAI embeddings module continues using OpenAI client exclusively without any modifications
- **FR021**: Risk analysis module works transparently with Chutes models
- **FR022**: Risk analysis adapts prompt/response format if Chutes differs from existing providers
- **FR023**: All existing providers (OpenAI, Anthropic) function identically after Chutes integration

**Testing & Validation**

- **FR024**: Unit tests for ChutesProvider with mocked API responses achieve >80% code coverage
- **FR025**: Integration tests validate CLI and Web UI flows end-to-end with Chutes models
- **FR026**: Regression tests prove OpenAI embeddings return identical results before and after integration
- **FR027**: All existing provider tests pass without modification

### Non-Functional Requirements

- **NFR001**: Code follows project PEP8 style conventions and passes linter with 100% compliance
- **NFR002**: All new code includes comprehensive inline comments explaining Chutes-specific logic and integration points
- **NFR003**: No new dependencies added to `requirements.txt` (use existing HTTP client, config libraries)
- **NFR004**: Provider pattern conformance - ChutesProvider follows exact same architecture patterns as existing providers
- **NFR005**: Performance - Chutes model listing appears in Web UI dropdown within 2 seconds of page load
- **NFR006**: Maintainability - Integration pattern documented for future provider additions (Google PaLM, Cohere, local LLMs)
- **NFR007**: Error resilience - Application never crashes or throws unhandled exceptions when Chutes API unavailable

---

## User Journeys

### Journey 1: Power User - Experimenting with Chutes Models

**Actor**: Advanced AlpacaTradingAgent user exploring alternative LLM providers

**Goal**: Select a Chutes.ai model for market analysis and execute a trading workflow

**Happy Path**:
1. User opens AlpacaTradingAgent Web UI
2. User navigates to model selection dropdown
3. User sees new "Chutes.ai" section with available Chutes (UUIDs or names if available)
4. User selects a Chutes model (e.g., "Chutes.ai - aa5ff190-f995-5edf-9331-ea8fc5734f3e")
5. User configures analysis parameters (ticker, date, selected analysts)
6. User clicks "Start Analysis"
7. System executes analysis using selected Chutes model
8. Risk analysis runs successfully with Chutes model
9. Trading decision generated and displayed
10. User can execute trade or export analysis results

**Alternative Path (CLI)**:
1. User opens terminal
2. User runs: `python -m cli.main --ticker AAPL --model aa5ff190-f995-5edf-9331-ea8fc5734f3e`
3. CLI recognizes UUID as Chutes model
4. Analysis executes with Chutes provider
5. Results displayed in terminal

**Error Cases**:
- Chutes API key not configured → Clear error message: "CHUTES_API_KEY not found in configuration. Set it in .env file."
- Invalid Chutes UUID → "Model aa5ff190-invalid not found in Chutes.ai"
- Chutes API unavailable → "Chutes.ai API unreachable. Using fallback provider or try again later."

### Journey 2: Developer - Integrating Chutes into Existing Workflows

**Actor**: Developer building AlpacaTradingAgent locally or integrating into CI/CD

**Goal**: Verify that Chutes provider works alongside existing providers without breaking anything

**Happy Path**:
1. Developer clones feature branch `add-chute-provider`
2. Developer copies `.env.example` to `.env` and adds CHUTES_API_KEY
3. Developer runs test suite: `pytest tests/`
4. All tests pass including new ChutesProvider tests and regression tests
5. Developer runs Web UI: `python run_webui_dash.py`
6. Web UI loads successfully, model dropdown shows both OpenAI AND Chutes options
7. Developer selects Chutes model and runs analysis
8. Analysis completes successfully
9. Developer selects OpenAI model and runs same analysis
10. Both results are valid, embeddings unchanged, risk analysis consistent
11. Developer merges PR with confidence

**Error Case**:
- CHUTES_API_KEY not set → Tests skip Chutes integration tests but all regression tests still pass
- Chutes model selection fails → Error handled gracefully, fallback to OpenAI available

**Verification Checklist**:
- ✓ Existing tests pass unchanged
- ✓ New ChutesProvider tests pass
- ✓ Embeddings produce identical output
- ✓ Risk analysis works with Chutes
- ✓ CLI backward compatibility verified
- ✓ Web UI backward compatibility verified

---

## UX Design Principles

1. **Seamless Integration** - Chutes models should appear naturally in existing UI/CLI workflows without disruption or special handling
2. **Clear Attribution** - Model source (provider) clearly visible in dropdowns and logs to help users understand which LLM they're using
3. **Graceful Degradation** - If Chutes API fails, system should offer alternative providers or clear error messages, not crash
4. **Consistency** - Chutes selection and usage follows identical patterns as existing providers (no special syntax or logic)
5. **Progressive Disclosure** - Advanced users access Chutes via CLI directly; UI users see models grouped by provider

---

## User Interface Design Goals

**Web UI (Dash):**
- Model dropdown organizes providers as optgroups: "OpenAI Models", "Anthropic Models", "Chutes.ai Models"
- Each Chutes model displays UUID (primary identifier) with optional human-readable name if available from API
- No visual distinction needed - Chutes models integrate seamlessly with existing offerings
- Tooltip shows provider information on hover (optional enhancement)

**CLI:**
- Model selection via `--model <uuid>` works transparently regardless of provider
- Help text updated to mention Chutes.ai and UUID format
- Error messages reference which provider failed and why (e.g., "Chutes model not found" vs "OpenAI model not found")

**Backend:**
- JSON responses from model listing endpoint include provider metadata for grouping
- No breaking changes to existing API contracts

---

## Epic List

### Epic 1: Discovery & ChutesProvider Implementation (Foundation)
**Goal**: Analyze existing provider patterns and implement ChutesProvider class following established architecture  
**Estimated Stories**: 5-7  
**Why First**: Establishes the core provider class before integration into CLI/Web UI; validates provider pattern conformance early

### Epic 2: Configuration & CLI Integration
**Goal**: Add CHUTES_API_KEY to config system and enable model selection via CLI  
**Estimated Stories**: 4-5  
**Why Second**: Builds on Epic 1; provides simplest integration path (CLI) before Web UI complexity

### Epic 3: Web UI Integration
**Goal**: Extend Web UI model dropdown to display and allow selection of Chutes models  
**Estimated Stories**: 3-4  
**Why Third**: Builds on Epic 2; adds user-friendly Web interface for Chutes selection

### Epic 4: Critical Module Validation (Risk Analysis & Embeddings Isolation)
**Goal**: Validate risk analysis works with Chutes and verify OpenAI embeddings remain isolated  
**Estimated Stories**: 3-5  
**Why Fourth**: Cross-cutting concern that validates core assumptions; must happen after Chutes can be selected but before release

### Epic 5: Testing & Quality Assurance
**Goal**: Comprehensive testing (unit, integration, regression) and documentation  
**Estimated Stories**: 4-6  
**Why Fifth**: Happens in parallel with development but full validation happens after all features integrated

**Total Estimated Stories**: 19-27 stories (within Level 3 range of 15-40)

> **Note:** Detailed epic breakdown with full story specifications is available in [epics.md](./epics.md)

---

## Out of Scope

**Deferred to Phase 2 (Post-MVP)**:
- Chutes model metadata fetching (human-readable names beyond UUID)
- Advanced model discovery or categorization
- Performance optimization or caching of Chutes model lists
- Cost tracking or per-provider analytics
- Model comparison UI between providers
- Automatic failover between providers
- Chutes-specific prompt optimization

**Explicitly NOT Included**:
- Modifications to existing OpenAI or Anthropic provider implementations
- Changes to OpenAI embeddings functionality
- Refactoring of provider architecture (extending only, not redesigning)
- Support for Chutes.ai features beyond basic chat completion
- Migration or modification of existing user configurations
