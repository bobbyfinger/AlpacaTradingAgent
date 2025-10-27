# AlpacaTradingAgent - Documentation Index

**Generated:** 2025-10-26  
**Project Type:** Python Multi-Agent LLM Trading System  
**Architecture:** Backend + Web (Monolith)

---

## Project Overview

**AlpacaTradingAgent** est un framework de trading multi-agents basé sur LLM qui intègre l'API Alpaca pour le trading en temps réel. Le système utilise 10 agents spécialisés orchestrés via LangGraph pour analyser les marchés (stocks et crypto) et exécuter des décisions de trading.

### Quick Reference

- **Primary Language:** Python 3.10+
- **Main Framework:** LangGraph + LangChain
- **Web Framework:** Dash 3.0+
- **Trading API:** Alpaca Markets
- **Vector Store:** ChromaDB
- **LLM Provider:** OpenAI (GPT-4o-mini, o3-mini)

### Key Features

- ✅ **10 AI Agents:** 5 analystes + 2 researchers + 1 trader + 2 managers
- ✅ **Parallel Execution:** Analystes s'exécutent simultanément (ThreadPoolExecutor)
- ✅ **Real-Time Trading:** Intégration Alpaca API (paper & live)
- ✅ **Dual Assets:** Support stocks et crypto (BTC/USD, ETH/USD, etc.)
- ✅ **Interactive Web UI:** Interface Dash avec graphiques temps réel
- ✅ **CLI Interface:** Terminal interactif avec Rich
- ✅ **Memory System:** ChromaDB pour apprentissage des décisions passées
- ✅ **EOD Trading:** Optimisé pour positions overnight

---

## Generated Documentation

### Architecture Documentation

- **[Multi-Agent System Architecture](./agents-architecture.md)**
  - Détails des 10 agents (Market, News, Social, Fundamentals, Macro, Bull, Bear, Trader, Managers)
  - Outils et indicateurs utilisés par chaque agent
  - Patterns d'exécution et intégration Alpaca

- **[LangGraph Workflow Architecture](./graph-workflow-architecture.md)**
  - Orchestration du workflow multi-agents
  - Exécution parallèle et débats itératifs
  - State management et conditional logic
  - Integration points (ChromaDB, Alpaca, OpenAI)

- **[Web UI Architecture](./webui-architecture.md)**
  - Structure Dash 3.0+ application
  - Components, callbacks, et state management
  - Real-time updates et trading interface
  - Extension points

### Code Structure

- **[Source Tree Analysis](./source-tree-analysis.md)**
  - Complete directory structure
  - Critical code paths
  - Data flow architecture
  - Integration points

### Development

- **[Development Guide](./development-guide.md)**
  - Installation et setup
  - Configuration API keys
  - Running (Web UI, CLI, Docker)
  - Development workflow
  - Adding new analysts/data sources
  - Testing et debugging

---

## Existing Documentation

- **[README.md](../README.md)** - Main project documentation, features, installation
- **[webui/README.md](../webui/README.md)** - Web UI structure and usage

---

## Getting Started

### 1. Installation Quick Start

```bash
# Clone repository
git clone https://github.com/TauricResearch/TradingAgents.git
cd TradingAgents

# Create environment
conda create -n alpacatradingagent python=3.13
conda activate alpacatradingagent

# Install dependencies
pip install -r requirements.txt

# Configure API keys
cp env.sample .env
# Edit .env with your API keys
```

### 2. Run Web UI

```bash
python run_webui_dash.py
```

Access at: **http://localhost:7860**

### 3. Run CLI

```bash
python -m cli.main
```

---

## Architecture at a Glance

### Multi-Agent System

```
┌─────────────────────────────────────────────────┐
│         Parallel Analyst Execution              │
├─────────────────────────────────────────────────┤
│  Market    Social    News   Fundamentals  Macro │
│ Analyst   Analyst  Analyst   Analyst    Analyst │
│    ↓         ↓        ↓         ↓          ↓    │
│         Research Manager (Synthesis)            │
├─────────────────────────────────────────────────┤
│         Bull/Bear Debate (Iterative)            │
│    Bull Researcher ⇄ Bear Researcher            │
│              ↓                                   │
│        Invest Judge → Refined Plan               │
├─────────────────────────────────────────────────┤
│              Trader Decision                     │
│    (Integrates Live Alpaca Position)            │
├─────────────────────────────────────────────────┤
│       Risk Management Debate                     │
│    Risk Manager ⇄ Trader Response               │
│              ↓                                   │
│        Final Decision: BUY/HOLD/SELL            │
├─────────────────────────────────────────────────┤
│    Alpaca Execution (if auto_execute=True)      │
└─────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **LLM Orchestration** | LangChain + LangGraph | Multi-agent workflow |
| **AI Models** | OpenAI GPT-4o-mini, o3-mini | Agent reasoning |
| **Trading API** | Alpaca Markets | Real-time trading & data |
| **Web Framework** | Dash 3.0+ (Flask backend) | Interactive UI |
| **Data Viz** | Plotly | Charts & graphs |
| **Vector Store** | ChromaDB | Decision memory |
| **Financial Data** | Finnhub, FRED, Yahoo Finance | Market data |
| **Social Data** | Reddit (PRAW), Twitter | Sentiment analysis |
| **Crypto Data** | CoinDesk, DeFi Llama | Crypto news & metrics |

---

## Project Statistics

- **Total Python Files:** ~75
  - tradingagents/: ~45 files
  - webui/: ~25 files
  - cli/: ~3 files
- **Total Agents:** 10
  - Analysts: 5
  - Researchers: 2
  - Trader: 1
  - Managers: 2
- **Data Sources:** 9 APIs
- **Supported Assets:** Stocks + Crypto

---

## Key Directories

```
/home/thomas/projects/brain_project/bot_H/feature/add-chute-provider/
├── tradingagents/       # Core multi-agent system
│   ├── agents/          # 10 AI agents
│   ├── graph/           # LangGraph orchestration
│   └── dataflows/       # Data source integrations
├── webui/               # Dash web interface
├── cli/                 # Terminal interface
├── docs/                # Generated documentation (this folder)
├── assets/              # Screenshots and images
└── run_webui_dash.py    # Main web launcher
```

---

## Quick Links by Task

### For Users

- **First time setup:** [Development Guide - Installation](./development-guide.md#installation)
- **Running the app:** [Development Guide - Running](./development-guide.md#running-the-application)
- **Web UI features:** [Web UI Architecture](./webui-architecture.md)
- **Troubleshooting:** [Development Guide - Troubleshooting](./development-guide.md#troubleshooting)

### For Developers

- **Code structure:** [Source Tree Analysis](./source-tree-analysis.md)
- **Agent system:** [Agents Architecture](./agents-architecture.md)
- **Workflow logic:** [Graph Workflow Architecture](./graph-workflow-architecture.md)
- **Adding features:** [Development Guide - Development Tasks](./development-guide.md#common-development-tasks)
- **Testing:** [Development Guide - Testing](./development-guide.md#testing)

### For Understanding

- **How agents work:** [Agents Architecture - Pattern d'Exécution](./agents-architecture.md#pattern-dexécution-des-agents)
- **Data flow:** [Source Tree Analysis - Data Flow](./source-tree-analysis.md#data-flow-architecture)
- **LangGraph workflow:** [Graph Workflow Architecture - Workflow Flow](./graph-workflow-architecture.md#workflow-flow)
- **Trading modes:** [Agents Architecture - Mode de Trading](./agents-architecture.md#mode-de-trading)

---

## Configuration

### Required API Keys

1. **OpenAI API Key** - LLM agent reasoning
2. **Alpaca API Keys** - Trading and market data
3. **Finnhub API Key** - Stock news
4. **FRED API Key** - Macroeconomic data
5. **CoinDesk API Key** (Optional) - Crypto news
6. **Twitter Bearer Token** (Optional) - Social sentiment

See: [Development Guide - API Keys](./development-guide.md#required-api-keys)

### Trading Modes

- **Investment Mode:** `allow_shorts=False` → BUY/HOLD/SELL (long-only)
- **Trading Mode:** `allow_shorts=True` → LONG/NEUTRAL/SHORT (with shorts)

### LLM Configuration

- **Deep Think LLM:** o3-mini (complex reasoning)
- **Quick Think LLM:** gpt-4o-mini (fast operations)

See: [Development Guide - Configuration](./development-guide.md#configuration)

---

## Support & Resources

### Documentation

- This index and linked documents
- Inline code comments
- Original framework: [TradingAgents GitHub](https://github.com/TauricResearch/TradingAgents)

### External Resources

- **Alpaca API Docs:** https://docs.alpaca.markets/
- **LangChain Docs:** https://python.langchain.com/
- **LangGraph Docs:** https://langchain-ai.github.io/langgraph/
- **Dash Documentation:** https://dash.plotly.com/

### Community

- GitHub Issues for bug reports
- Pull requests welcome
- See README.md for contribution guidelines

---

## License

Apache License 2.0 - See [LICENSE](../LICENSE) file

---

## Citation

If using this project, please cite the original TradingAgents work:

```bibtex
@misc{xiao2025tradingagentsmultiagentsllmfinancial,
      title={TradingAgents: Multi-Agents LLM Financial Trading Framework}, 
      author={Yijia Xiao and Edward Sun and Di Luo and Wei Wang},
      year={2025},
      eprint={2412.20138},
      archivePrefix={arXiv},
      primaryClass={q-fin.TR},
      url={https://arxiv.org/abs/2412.20138}, 
}
```

---

## Next Steps

1. ✅ **Read:** [Development Guide](./development-guide.md) for installation
2. ✅ **Configure:** Set up API keys in `.env`
3. ✅ **Run:** Start web UI with `python run_webui_dash.py`
4. ✅ **Explore:** Test with paper trading (`ALPACA_USE_PAPER=True`)
5. ✅ **Develop:** Extend with custom analysts or data sources

For brownfield PRD or new feature development, point BMM workflows to this **index.md** as the project documentation source.

---

**Documentation maintained by:** BMad Master (document-project workflow)  
**Last Updated:** 2025-10-26 21:40:00 UTC
