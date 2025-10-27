# AlpacaTradingAgent - Source Tree Analysis

## Project Root Structure

```
/home/thomas/projects/brain_project/bot_H/feature/add-chute-provider/
├── tradingagents/          # Core trading agents package
├── webui/                  # Dash web interface
├── cli/                    # Command-line interface
├── assets/                 # Static assets (images, screenshots)
├── docs/                   # Generated documentation
├── requirements.txt        # Python dependencies
├── setup.py               # Package setup
├── run_webui_dash.py      # Web UI launcher
├── run_webui_dash_debug.py # Web UI debug launcher
├── docker-compose.yml     # Docker composition
├── Dockerfile             # Docker image definition
├── env.sample             # Environment variables template
├── .gitignore
├── .dockerignore
├── LICENSE
└── README.md              # Main project documentation
```

## Core Package: tradingagents/

**Main trading agents framework package**

```
tradingagents/
├── agents/                         # Multi-agent system
│   ├── analysts/                   # 5 Specialist analysts
│   │   ├── market_analyst.py      # Technical analysis (EOD trading)
│   │   ├── social_media_analyst.py # Social sentiment (Reddit, Twitter)
│   │   ├── news_analyst.py        # News analysis (Finnhub, Google)
│   │   ├── fundamentals_analyst.py # Financial fundamentals
│   │   └── macro_analyst.py       # Macroeconomic analysis (FRED)
│   │
│   ├── researchers/                # Bull/Bear research team
│   │   ├── bull_researcher.py     # Bullish perspective
│   │   └── bear_researcher.py     # Bearish perspective
│   │
│   ├── managers/                   # Coordination & risk
│   │   ├── research_manager.py    # Synthesizes analyst reports
│   │   └── risk_manager.py        # Portfolio risk management
│   │
│   ├── trader/                     # Trading execution
│   │   └── trader.py              # Final trading decisions
│   │
│   ├── risk_mgmt/                  # Risk debate agents
│   │   ├── aggressive_debator.py  # Aggressive risk stance
│   │   ├── conservative_debator.py # Conservative risk stance
│   │   └── neutral_debator.py     # Neutral risk stance
│   │
│   ├── utils/                      # Agent utilities
│   │   ├── agent_states.py        # State definitions (AgentState, DebateState)
│   │   ├── agent_utils.py         # Toolkit class (data source interface)
│   │   ├── agent_trading_modes.py # Investment vs Trading mode logic
│   │   └── memory.py              # ChromaDB memory management
│   │
│   └── __init__.py
│
├── graph/                          # LangGraph workflow orchestration
│   ├── trading_graph.py           # Main TradingAgentsGraph class
│   ├── setup.py                   # Graph setup & parallel execution
│   ├── conditional_logic.py       # Debate routing logic
│   ├── propagation.py             # Signal propagation
│   ├── reflection.py              # Post-trade reflection
│   ├── signal_processing.py       # Trading signal processing
│   └── __init__.py
│
├── dataflows/                      # Data source integrations
│   ├── alpaca_utils.py            # Alpaca API integration (trading, data)
│   ├── finnhub_utils.py           # Finnhub API (stock news, data)
│   ├── coindesk_utils.py          # CoinDesk API (crypto news)
│   ├── defillama_utils.py         # DeFi Llama (DeFi crypto data)
│   ├── googlenews_utils.py        # Google News scraping
│   ├── reddit_utils.py            # Reddit sentiment (PRAW)
│   ├── macro_utils.py             # FRED macroeconomic data
│   ├── earnings_utils.py          # Earnings reports
│   ├── yfin_utils.py              # Yahoo Finance data
│   ├── stockstats_utils.py        # Technical indicators
│   ├── ticker_utils.py            # Ticker validation & formatting
│   ├── utils.py                   # General utilities
│   ├── interface.py               # Unified data interface
│   ├── config.py                  # API keys management
│   ├── data_cache/                # Cached API responses
│   └── __init__.py
│
├── default_config.py               # Default configuration
├── error_diagnostics.py            # Error handling utilities
└── __init__.py
```

### Key Entry Points

- **`tradingagents/graph/trading_graph.py`** - Main orchestrator class
- **`tradingagents/default_config.py`** - Configuration defaults
- **`tradingagents/dataflows/interface.py`** - Unified data access layer

### Critical Directories Explained

#### agents/analysts/
Contains 5 specialized LLM agents that analyze different market aspects:
- Each analyst has access to specific tools via Toolkit
- Executes in parallel using ThreadPoolExecutor
- Returns structured reports with markdown tables

#### agents/researchers/
Bull and Bear researchers engage in iterative debates:
- Review analyst reports and investment plan
- Provide opposing viewpoints
- Debate until consensus or max rounds reached

#### agents/trader/
Final decision maker:
- Synthesizes all analyses
- Integrates live Alpaca position data
- Applies risk management rules
- Outputs: BUY/HOLD/SELL or LONG/NEUTRAL/SHORT

#### graph/
LangGraph workflow implementation:
- Parallel analyst execution
- Iterative debate loops
- Conditional routing based on debate rounds
- State management across agents

#### dataflows/
External data source integrations:
- **Alpaca:** Trading execution + OHLCV data
- **Finnhub:** Stock news and financials
- **CoinDesk:** Crypto news
- **Reddit:** Social sentiment via PRAW
- **FRED:** Macroeconomic indicators
- **Yahoo Finance:** Historical price data
- **StockStats:** Technical indicator calculations

## Web UI: webui/

**Dash 3.0+ interactive web interface**

```
webui/
├── app_dash.py                    # Main Dash application
├── layout.py                      # UI layout composition
│
├── components/                    # Reusable UI components
│   ├── header.py                  # App header with logo
│   ├── config_panel.py            # Configuration panel (ticker, date, analysts)
│   ├── chart_panel.py             # Plotly price charts
│   ├── status_panel.py            # Agent status table (real-time)
│   ├── reports_panel.py           # Tabbed analyst reports
│   ├── decision_panel.py          # Trading decision display
│   ├── alpaca_account.py          # Alpaca account info & positions
│   ├── analysis.py                # Analysis runner (threading)
│   ├── prompt_modal.py            # LLM prompt viewer modal
│   ├── tool_outputs_modal.py      # Tool outputs viewer
│   └── ui.py                      # UI helper functions
│
├── callbacks/                     # Dash callback handlers
│   ├── control_callbacks.py       # Start/stop analysis
│   ├── trading_callbacks.py       # Execute trades, liquidate positions
│   ├── status_callbacks.py        # Real-time status updates
│   ├── report_callbacks.py        # Report display logic
│   ├── chart_callbacks.py         # Chart updates
│   └── storage_callbacks.py       # LocalStorage persistence
│
├── utils/                         # Utility functions
│   ├── state.py                   # AppState class (thread-safe)
│   ├── charts.py                  # Plotly chart creation
│   ├── storage.py                 # LocalStorage interface
│   ├── market_hours.py            # Market hours detection
│   ├── prompt_capture.py          # Capture LLM prompts
│   ├── report_validator.py        # Validate report structure
│   ├── styles.py                  # CSS constants
│   ├── reddit_fix.py              # Reddit API fixes
│   └── state_fix.py               # State recovery utilities
│
├── config/
│   └── constants.py               # Global constants
│
├── assets/
│   └── custom.css                 # Custom CSS styles
│
├── README.md
└── __init__.py
```

### Web UI Architecture Highlights

**Components:**
- Bootstrap 5 Darkly theme
- Responsive grid layout
- Real-time updates via Interval component
- Tabbed navigation for reports

**State Management:**
- Thread-safe `AppState` singleton
- Shared between analysis runner and callbacks
- Persists: agent_statuses, results, decisions

**Analysis Flow:**
1. User configures ticker, date, analysts
2. `control_callbacks.py` starts analysis in background thread
3. `AnalysisRunner` executes `TradingAgentsGraph.propagate()`
4. Real-time status updates via `status_callbacks.py`
5. Results displayed in tabbed reports
6. Execute button triggers Alpaca trade

## CLI: cli/

**Command-line interface for terminal usage**

```
cli/
├── main.py                        # CLI entry point (Rich/Questionary)
├── utils.py                       # CLI utilities
├── models.py                      # CLI data models
├── static/
│   └── welcome.txt                # ASCII welcome banner
└── __init__.py
```

**Features:**
- Interactive prompts (Questionary)
- Rich terminal formatting
- Progress bars and status displays
- Supports multi-symbol analysis
- CSV export of results

**Usage:**
```bash
python -m cli.main
```

## Assets: assets/

**Static assets for documentation**

```
assets/
├── cli/                           # CLI screenshots
│   ├── cli_init.png
│   ├── cli_news.png
│   ├── cli_technical.png
│   └── cli_transaction.png
├── schema.png                     # Architecture diagram
├── config_and_chart.png           # Web UI config panel
├── portfolio.png                  # Portfolio view
└── reports.png                    # Reports interface
```

## Documentation: docs/

**Generated documentation (current workflow output)**

```
docs/
├── agents-architecture.md          # Multi-agent system docs
├── graph-workflow-architecture.md  # LangGraph workflow docs
├── webui-architecture.md           # Web UI architecture
├── source-tree-analysis.md         # This file
├── project-scan-report.json        # Workflow state
└── stories/                        # User stories (BMM workflow)
```

## Configuration Files

### requirements.txt
**Python dependencies (31 packages):**
- LangChain ecosystem (langchain-openai, langgraph, langchain-experimental)
- Data & Analysis (pandas, stockstats, plotly)
- Web frameworks (dash, flask, gradio)
- APIs (finnhub-python, alpaca-py, praw)
- Vector store (chromadb)
- CLI (rich, questionary)

### setup.py
**Package definition:**
- Package name: `tradingagents`
- Version: 0.1.0
- Entry points: CLI commands
- Python: >= 3.10

### env.sample
**Required environment variables:**
- `OPENAI_API_KEY` - OpenAI API key
- `ALPACA_API_KEY` - Alpaca API key
- `ALPACA_SECRET_KEY` - Alpaca secret key
- `ALPACA_USE_PAPER` - Paper vs live trading
- `FINNHUB_API_KEY` - Finnhub API key
- `FRED_API_KEY` - FRED API key
- `COINDESK_API_KEY` - CoinDesk API key
- `TWITTER_BEARER_TOKEN` - Twitter API (optional)

### docker-compose.yml
**Docker services:**
- Main app service
- Port mapping: 7860
- Volume mounts for data persistence
- Environment variable injection

### Dockerfile
**Container definition:**
- Base: Python 3.10+ slim
- Working directory: /app
- Installs requirements
- Exposes port 7860
- CMD: `python run_webui_dash.py`

## Data Flow Architecture

```
User Input (CLI/WebUI)
    ↓
TradingAgentsGraph.propagate(ticker, date)
    ↓
[Parallel Execution]
    ├→ Market Analyst → Alpaca/StockStats → Technical Report
    ├→ Social Analyst → Reddit/Twitter → Sentiment Report
    ├→ News Analyst → Finnhub/Google → News Report
    ├→ Fundamental Analyst → Earnings → Fundamentals Report
    └→ Macro Analyst → FRED → Macro Report
    ↓
Research Manager → Investment Plan
    ↓
[Bull/Bear Debate Loop]
    ├→ Bull Researcher → Bullish Case
    ├→ Bear Researcher → Bearish Case
    └→ Invest Judge → Refined Plan
    ↓
Trader → Trading Decision (BUY/HOLD/SELL)
    ↓
[Risk Discussion Loop]
    ├→ Risk Manager → Risk Assessment
    └→ Trader Response → Final Decision
    ↓
Alpaca Execution (if auto_execute=True)
    ↓
Results → UI Display / CLI Output
```

## Integration Points

### Alpaca API
- **Trading:** Order execution (market, limit)
- **Data:** Real-time OHLCV bars
- **Account:** Positions, buying power, P&L
- **Files:** `tradingagents/dataflows/alpaca_utils.py`

### ChromaDB (Vector Store)
- **Purpose:** Store past trading decisions for learning
- **Collections:** bull_memory, bear_memory, trader_memory, etc.
- **Retrieval:** Similarity search (n_matches=2)
- **Files:** `tradingagents/agents/utils/memory.py`

### OpenAI API
- **Models:** GPT-4o-mini, o3-mini
- **Usage:** All agent reasoning and decision making
- **Configuration:** Temperature, model selection per agent type
- **Files:** All agent files in `tradingagents/agents/`

## Critical Code Paths

### Startup Sequence
1. Load environment variables (`.env`)
2. Initialize LLMs (OpenAI)
3. Create Toolkit (data source interface)
4. Initialize memories (ChromaDB)
5. Build LangGraph workflow
6. Start web server or CLI

### Analysis Execution
1. User provides ticker + date
2. Create initial AgentState
3. Execute parallel analysts (ThreadPoolExecutor)
4. Synthesize reports (Research Manager)
5. Debate loop (Bull vs Bear)
6. Final decision (Trader)
7. Risk validation (Risk Manager)
8. Display/execute results

### Trade Execution
1. Trader makes recommendation
2. Risk manager validates
3. If auto_execute: `AlpacaUtils.execute_trade()`
4. Store decision in memory for learning
5. Update UI with results

## Extension Points

To add new features:

1. **New Analyst:** Create in `tradingagents/agents/analysts/`
2. **New Data Source:** Add in `tradingagents/dataflows/`
3. **New UI Component:** Add in `webui/components/`
4. **New Callback:** Add in `webui/callbacks/`
5. **New Configuration:** Update `default_config.py`

## File Count Summary

- **Python files:** ~75 total
  - tradingagents/: ~45 files
  - webui/: ~25 files
  - cli/: ~3 files
- **Configuration:** 5 files
- **Documentation:** 5+ files (generated)
- **Assets:** 7 images
