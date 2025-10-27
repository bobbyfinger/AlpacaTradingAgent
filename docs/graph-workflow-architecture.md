# LangGraph Workflow Architecture

## Overview

Le système AlpacaTradingAgent utilise **LangGraph** pour orchestrer un workflow multi-agents complexe avec exécution parallèle, débats itératifs et prise de décision collective.

## Classe Principale: TradingAgentsGraph

**Fichier:** `tradingagents/graph/trading_graph.py`

### Initialization

```python
TradingAgentsGraph(
    selected_analysts=["market", "social", "news", "fundamentals", "macro"],
    debug=False,
    config=None
)
```

**Composants Initialisés:**

1. **LLMs:**
   - `deep_thinking_llm`: GPT-4o / o3-mini (temp=0.2 si supporté)
   - `quick_thinking_llm`: GPT-4o-mini / gpt-5-mini (temp=0.2)

2. **Toolkit:** Interface unifiée vers data sources (Alpaca, Finnhub, Reddit, etc.)

3. **Memories (ChromaDB):**
   - `bull_memory`: Mémoire du researcher bullish
   - `bear_memory`: Mémoire du researcher bearish
   - `trader_memory`: Mémoire des décisions trader
   - `invest_judge_memory`: Mémoire du juge investment
   - `risk_manager_memory`: Mémoire du risk manager

4. **Tool Nodes:** Noeuds LangGraph par type d'analyste
   - `market`: Alpaca data, indicators, crypto news
   - `social`: Reddit, Twitter sentiment
   - `news`: Finnhub, Google News, CoinDesk
   - `fundamentals`: Earnings, financials, DeFi data
   - `macro`: FRED economic data

5. **Components:**
   - `ConditionalLogic`: Gestion des boucles de débat
   - `GraphSetup`: Construction du graph LangGraph
   - `Propagator`: Propagation des signaux
   - `Reflector`: Réflexion post-trade
   - `SignalProcessor`: Traitement des signaux de trading

## GraphSetup - Construction du Workflow

**Fichier:** `tradingagents/graph/setup.py`

### Parallel Analysts Execution

**Fonction clé:** `_create_parallel_analysts_coordinator()`

**Workflow:**

1. **Exécution Parallèle des Analystes:**
   ```python
   with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
       futures = executor.map(execute_single_analyst, analyst_items)
   ```

2. **Pour chaque analyste:**
   - Deep copy du state
   - Exécution du node analyste
   - Si tool calls → Exécution via ToolNode
   - Merge des résultats dans state global

3. **UI State Updates:**
   - `in_progress` au démarrage
   - `completed` après exécution
   - Intégration avec `webui.utils.state.app_state`

### Graph States

**AgentState** (Principal State)
```python
class AgentState:
    messages: List[BaseMessage]
    company_of_interest: str
    trade_date: str
    market_report: str
    sentiment_report: str
    news_report: str
    fundamentals_report: str
    macro_report: str
    investment_plan: str
    trader_investment_plan: str
    current_position: str  # "LONG", "SHORT", "NEUTRAL"
    recommended_action: str
    trading_mode: str
```

**InvestDebateState** (Bull/Bear Debate)
```python
class InvestDebateState:
    company_of_interest: str
    investment_plan: str
    bull_research: str
    bear_research: str
    rounds: int
```

**RiskDebateState** (Risk Management)
```python
class RiskDebateState:
    trader_investment_plan: str
    risk_concerns: str
    risk_discuss_rounds: int
```

## Workflow Flow

### Phase 1: Parallel Analysis
```
START → [Market, Social, News, Fundamentals, Macro] → (parallel execution)
```

Tous les analystes s'exécutent en parallèle avec leurs outils respectifs.

### Phase 2: Research Manager
```
Analysts Results → Research Manager → Investment Plan
```

Le Research Manager synthétise les 5 rapports d'analyse.

### Phase 3: Bull/Bear Debate
```
Investment Plan → Bull Researcher ⇄ Bear Researcher (iterative debate)
→ Invest Judge → Refined Investment Plan
```

**Max Rounds:** `config["max_debate_rounds"]` (default: 4)

### Phase 4: Trader Decision
```
Refined Plan + Live Alpaca Data → Trader → Trading Decision
```

### Phase 5: Risk Management Debate
```
Trading Decision → Risk Manager ⇄ Trader (risk discussion)
→ Final Decision
```

**Max Rounds:** `config["max_risk_discuss_rounds"]` (default: 3)

### Phase 6: Execution (if enabled)
```
Final Decision → Alpaca Trade Execution (if auto_execute_trades=True)
```

## Tool Nodes Configuration

Chaque analyste a accès à des outils spécifiques:

**Market Analyst:**
- `get_alpaca_data` (OHLCV)
- `get_stockstats_indicators_report_online`
- `get_coindesk_news` (crypto)

**Social Analyst:**
- `get_reddit_news`
- `get_twitter_sentiment` (if available)

**News Analyst:**
- `get_finnhub_news` (stocks)
- `get_google_news`
- `get_coindesk_news` (crypto)
- `get_reddit_news`

**Fundamentals Analyst:**
- `get_earnings_report`
- `get_defillama_data` (DeFi crypto)
- `get_company_financials`

**Macro Analyst:**
- `get_fred_data` (Federal Reserve Economic Data)
- `get_macro_indicators`

## Conditional Logic

**Fichier:** `tradingagents/graph/conditional_logic.py`

Gère les conditions de routing du graph:

1. **should_continue_debate():**
   - Continue si rounds < max_debate_rounds
   - Stop si consensus atteint

2. **should_continue_risk_discussion():**
   - Continue si risk_discuss_rounds < max
   - Stop si risk accepté

3. **route_to_execution():**
   - Si `auto_execute_trades=True` → Alpaca execution
   - Sinon → END

## Integration Points

### Web UI Integration
- **State Management:** `webui/utils/state.py`
  - Shared `app_state` pour status updates
  - Real-time progress tracking

- **Callbacks:** `webui/callbacks/`
  - `control_callbacks.py`: Start/stop analysis
  - `trading_callbacks.py`: Execute trades
  - `status_callbacks.py`: UI updates
  - `report_callbacks.py`: Display reports

### Alpaca Integration
- **Live Position:** `AlpacaUtils.get_current_position_state()`
- **Account Info:** `AlpacaUtils.get_account_info()`
- **Execute Trade:** `AlpacaUtils.execute_trade()`

### Memory Integration (ChromaDB)
- **Store Decision:** `memory.store(situation, decision, outcome)`
- **Retrieve Similar:** `memory.get_memories(situation, n_matches=2)`
- Permet apprentissage des décisions passées

## Configuration Options

```python
DEFAULT_CONFIG = {
    "deep_think_llm": "o3-mini",
    "quick_think_llm": "gpt-4o-mini",
    "max_debate_rounds": 4,
    "max_risk_discuss_rounds": 3,
    "allow_shorts": False,  # Investment vs Trading mode
    "online_tools": True,   # Use live data
    "auto_execute_trades": False,
    "max_recur_limit": 200,
}
```

## Error Handling

- **Tool Call Errors:** Captured et retournés comme ToolMessage
- **LLM Errors:** Retry logic dans toolkit
- **Parallel Execution:** ThreadPoolExecutor avec timeout
- **State Conflicts:** Deep copy per analyst prevents race conditions

## Performance Optimizations

1. **Parallel Execution:** 5 analysts run simultaneously
2. **Caching:** Data cache in `dataflows/data_cache/`
3. **Conditional Tool Loading:** Only load tools needed by selected analysts
4. **Lazy LLM Init:** LLMs created only when needed

## Extensibility

Pour ajouter un nouvel analyste:

1. Créer agent function dans `tradingagents/agents/analysts/`
2. Ajouter tool node dans `_create_tool_nodes()`
3. Register dans `GraphSetup.setup_graph()`
4. Update `selected_analysts` parameter

Exemple: `"crypto_defi_analyst"` pourrait être ajouté pour analyse DeFi spécialisée.
