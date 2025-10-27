# Multi-Agent LLM Trading System - Architecture des Agents

## Vue d'Ensemble

Le système AlpacaTradingAgent utilise une architecture multi-agents basée sur LangChain et LangGraph, où chaque agent spécialisé contribue à l'analyse et à la décision de trading.

## Architecture des Agents

### 1. Market Analyst (Analyste Technique)
**Fichier:** `tradingagents/agents/analysts/market_analyst.py`

**Responsabilités:**
- Analyse technique EOD (End-of-Day) pour positions overnight
- Identification des points d'entrée/sortie optimaux
- Sélection d'indicateurs techniques (jusqu'à 8)

**Outils Disponibles:**
- `get_alpaca_data` / `get_stock_data_table` - Données OHLCV sur 90 jours
- `get_indicators_table` - Indicateurs techniques complets
- `get_stockstats_indicators_report_online` - Indicateurs personnalisés
- `get_coindesk_news` - Actualités crypto (pour actifs crypto)

**Indicateurs EOD Analysés:**
- **Momentum & Tendance:** EMA-10, SMA-20, SMA-50, RSI-14
- **MACD:** Signal de momentum, croisements pour timing overnight
- **Oscillateurs:** Stochastic %K/%D, Williams %R
- **Volatilité:** ATR, Bollinger Bands
- **Volume:** OBV, MFI

**Format de Sortie:**
```markdown
| Metric | Value | EOD Signal | Entry Level | Overnight Target | Stop Loss |
```

### 2. News Analyst (Analyste des Actualités)
**Fichier:** `tradingagents/agents/analysts/news_analyst.py`

**Responsabilités:**
- Identification des catalyseurs overnight et événements after-hours
- Analyse des changements de sentiment de fin de journée
- Évaluation du timing et de l'impact des événements

**Outils Disponibles:**
- `get_global_news_openai` - Actualités globales contextuelles
- `get_google_news` - Actualités Google Search
- `get_finnhub_news` / `get_coindesk_news` - Actualités spécifiques (stocks/crypto)
- `get_reddit_news` - Sentiment Reddit

**Priorités d'Analyse:**
- Catalyseurs overnight avec timing clair
- Impact magnitude (minor <2%, moderate 2-5%, major >5%)
- Durabilité de l'impact (overnight vs next-day)
- Patterns de réaction du marché

**Format de Sortie:**
```markdown
| News Event | Date/Time | Impact Level | Price Direction | EOD Trading Implication |
```

### 3. Trader Agent (Agent de Trading)
**Fichier:** `tradingagents/agents/trader/trader.py`

**Responsabilités:**
- Synthèse de toutes les analyses (market, news, fundamentals, macro, sentiment)
- Décision finale de trading (BUY/HOLD/SELL ou LONG/NEUTRAL/SHORT)
- Gestion de position et intégration avec Alpaca API
- Application du risk management

**Inputs:**
- Investment plan des analystes
- Position actuelle Alpaca (live)
- Account status (buying power, P&L)
- Mémoire des décisions passées (ChromaDB)

**Méthodologie EOD:**
- **Timing:** Décisions finales 10 minutes avant clôture (3:50-4:00 PM ET)
- **Risk Management:** 1-3% risque par trade, R/R 2:1 minimum
- **Position Sizing:** Basé sur ATR et gap risk overnight

**Format de Décision:**
```markdown
| Aspect | Details |
|--------|---------|
| Entry Price | $X.XX |
| Stop Loss | $X.XX |
| Target 1 | $X.XX |
| Target 2 | $X.XX |
| Risk/Reward | X:1 ratio |
| Position Size | X shares |
| Time Frame | X-X days |
```

**Conclusion:** `FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL**`

## Pattern d'Exécution des Agents

### Workflow Itératif avec Tools
Chaque agent suit ce pattern:

1. **Initialization:** Prompt ChatPromptTemplate avec system message + context
2. **Tool Binding:** LLM bind avec liste d'outils disponibles
3. **First Invocation:** Premier appel LLM avec historique messages
4. **Iterative Tool Calls:**
   ```python
   while result.additional_kwargs.get("tool_calls"):
       for tool_call in result.additional_kwargs["tool_calls"]:
           # Execute tool
           tool_result = tool_fn.invoke(tool_args)
           # Append to history
           messages_history.append(ai_tool_call_msg)
           messages_history.append(tool_msg)
       # Re-invoke with enriched context
       result = chain.invoke(messages_history)
   ```
5. **Final Proposal:** Si pas de "FINAL TRANSACTION PROPOSAL", génère recommandation finale

### Gestion du Contexte Crypto vs Stocks

Les agents détectent automatiquement le type d'actif:
```python
is_crypto = "/" in ticker or "USD" in ticker.upper()
```

**Pour Crypto:**
- Alpaca data pour prix (supporte crypto)
- CoinDesk news pour actualités crypto
- Analyse spécifique DeFi, regulation, adoption institutionnelle

**Pour Stocks:**
- Finnhub news
- Alpaca/yfinance data
- Analyse traditionnelle earnings, fundamentals

## Capture des Prompts

Tous les agents utilisent `capture_agent_prompt()` pour logging:
```python
capture_agent_prompt("market_report", complete_prompt, ticker)
```

Permet debugging et analyse des prompts envoyés au LLM.

## Intégration Alpaca Live Trading

Le Trader Agent s'intègre directement avec Alpaca:

**Position State:**
```python
current_position = AlpacaUtils.get_current_position_state(ticker)
# Returns: "LONG", "SHORT", or "NEUTRAL"
```

**Live Metrics:**
```python
positions_data = AlpacaUtils.get_positions_data()
account_info = AlpacaUtils.get_account_info()
# Buying power, P&L, cash disponible
```

## Mode de Trading

Le système supporte deux modes:

1. **Investment Mode** (`allow_shorts=False`)
   - Actions: BUY, HOLD, SELL
   - Long-only positions

2. **Trading Mode** (`allow_shorts=True`)
   - Actions: LONG, NEUTRAL, SHORT
   - Support du short selling avec margin

Configuration via `DEFAULT_CONFIG["allow_shorts"]`

## Agents Additionnels (Non Détaillés)

- **Social Sentiment Analyst:** `social_media_analyst.py`
- **Fundamental Analyst:** `fundamentals_analyst.py`
- **Macro Analyst:** `macro_analyst.py`
- **Bull/Bear Researchers:** `bull_researcher.py`, `bear_researcher.py`
- **Risk Manager:** `risk_manager.py`
- **Research Manager:** `research_manager.py`

Total: **5 analystes + 2 researchers + 1 trader + 2 managers = 10 agents**

## Technologies Utilisées

- **LangChain:** Orchestration LLM et tool calling
- **LangGraph:** Workflow graph multi-agents
- **OpenAI API:** GPT-4o-mini / o3-mini
- **ChromaDB:** Vector store pour mémoire des décisions
- **Alpaca API:** Trading live et données de marché
