# Web UI Architecture (Dash Application)

## Overview

L'interface web AlpacaTradingAgent est construite avec **Dash 3.0+**, fournissant une interface interactive pour le trading multi-agents avec Alpaca.

## Structure des Dossiers

```
webui/
├── app_dash.py           # Application Dash principale
├── layout.py             # Layout global de l'application
├── callbacks/            # Callbacks Dash (logique événementielle)
│   ├── control_callbacks.py     # Contrôle start/stop analyse
│   ├── trading_callbacks.py     # Exécution trades Alpaca
│   ├── status_callbacks.py      # Updates statut agents
│   ├── report_callbacks.py      # Affichage rapports
│   ├── chart_callbacks.py       # Mise à jour graphiques
│   └── storage_callbacks.py     # Persistence données
├── components/          # Composants UI réutilisables
│   ├── header.py               # Header avec logo
│   ├── config_panel.py         # Panel configuration (ticker, date, LLM)
│   ├── chart_panel.py          # Graphiques Plotly
│   ├── status_panel.py         # Statut agents en temps réel
│   ├── reports_panel.py        # Rapports tabulés
│   ├── decision_panel.py       # Décision finale trading
│   ├── alpaca_account.py       # Info compte Alpaca
│   ├── analysis.py             # Runner d'analyse
│   ├── prompt_modal.py         # Modal prompts agents
│   └── tool_outputs_modal.py   # Modal sorties outils
├── utils/               # Utilitaires
│   ├── state.py                # Gestion état application
│   ├── charts.py               # Création graphiques Plotly
│   ├── storage.py              # LocalStorage interface
│   ├── market_hours.py         # Détection heures de marché
│   ├── prompt_capture.py       # Capture prompts LLM
│   └── styles.py               # Constantes CSS/styles
├── config/
│   └── constants.py            # Constantes globales
└── assets/
    └── custom.css              # Styles CSS personnalisés
```

## Fichiers Principaux

### 1. app_dash.py - Application Dash

**Responsabilités:**
- Initialisation de l'app Dash avec thème Bootstrap
- Registration de tous les callbacks
- Fonction `run_app()` pour démarrage serveur

```python
app = Dash(
    __name__,
    external_stylesheets=[dbc.themes.DARKLY],
    suppress_callback_exceptions=True
)

def run_app(port=7860, debug=False):
    app.run(host='0.0.0.0', port=port, debug=debug)
```

### 2. layout.py - Structure UI

**Layout Global:**
- Container Bootstrap responsive
- Row/Col grid system
- Tabs pour navigation multi-sections

**Sections Principales:**
1. **Header:** Titre, logo, statut connexion
2. **Control Panel:** Configuration analyse
3. **Chart Panel:** Graphiques prix et indicateurs
4. **Status Panel:** Statut agents temps réel
5. **Reports Panel:** Rapports tabulés par analyste
6. **Decision Panel:** Décision finale et actions

### 3. components/analysis.py - Analysis Runner

**Classe:** `AnalysisRunner`

**Méthode principale:** `run_analysis(ticker, date, selected_analysts, config)`

**Workflow:**
1. Initialise `TradingAgentsGraph`
2. Lance `graph.propagate(ticker, date)` 
3. Met à jour `app_state` en temps réel
4. Retourne résultats (decision, reports)

**Threading:**
```python
analysis_thread = threading.Thread(
    target=self._run_async,
    args=(ticker, date, analysts, config)
)
analysis_thread.start()
```

### 4. utils/state.py - State Management

**Classe:** `AppState`

**Attributes:**
- `agent_statuses`: Dict[str, str] - Statut par agent
- `analysis_results`: Dict - Résultats analyse
- `trading_decision`: str - Décision finale
- `is_running`: bool - Analyse en cours

**Méthodes:**
- `update_agent_status(agent_name, status)` - Update statut agent
- `set_analysis_results(results)` - Stocker résultats
- `reset()` - Reset état

**Thread-Safe:** Utilise `threading.Lock()`

### 5. callbacks/ - Event Handlers

#### control_callbacks.py

**Callbacks:**
- `start_analysis()` - Démarre analyse multi-symboles
- `stop_analysis()` - Arrête analyse en cours
- `update_progress()` - Met à jour barre progression

**Pattern:**
```python
@app.callback(
    Output('analysis-output', 'children'),
    Input('start-button', 'n_clicks'),
    State('ticker-input', 'value'),
    prevent_initial_call=True
)
def start_analysis(n_clicks, ticker):
    runner = AnalysisRunner()
    results = runner.run_analysis(ticker, date, analysts, config)
    return format_results(results)
```

#### trading_callbacks.py

**Actions Alpaca:**
- `execute_trade()` - Exécute trade recommandé
- `liquidate_position()` - Liquide position existante
- `update_positions()` - Rafraîchit positions

**Intégration:**
```python
from tradingagents.dataflows.alpaca_utils import AlpacaUtils

@app.callback(...)
def execute_trade(action, symbol, quantity):
    result = AlpacaUtils.execute_trade(symbol, action, quantity)
    return success_message
```

#### status_callbacks.py

**Updates en temps réel:**
- Interval component (polling 1000ms)
- Update depuis `app_state.agent_statuses`
- Badges colorés (success/info/warning)

#### report_callbacks.py

**Affichage rapports:**
- Tabs pour chaque analyste
- Markdown rendering
- Collapsible sections
- Export PDF/JSON

#### chart_callbacks.py

**Graphiques Plotly:**
- Candlestick charts (OHLCV)
- Technical indicators overlays
- Volume bars
- Real-time updates

### 6. components/ - UI Components

#### alpaca_account.py

**Display:**
- Buying power
- Cash disponible
- Daily P&L
- Positions ouvertes (table)
- Recent orders (table)

**Data Source:** `AlpacaUtils.get_account_info()`

#### chart_panel.py

**Features:**
- Plotly candlestick chart
- Indicator overlays (EMA, SMA, Bollinger)
- Volume subplot
- Responsive resizing

#### status_panel.py

**Agent Status Table:**
```
| Agent              | Status      | Last Updated |
|--------------------|-------------|--------------|
| Market Analyst     | ✓ Complete  | 14:32:10     |
| News Analyst       | ⏳ Running  | 14:32:15     |
```

**Status Types:**
- `pending` - Gray badge
- `in_progress` - Blue badge
- `completed` - Green badge
- `error` - Red badge

#### reports_panel.py

**Tabbed Interface:**
```python
dbc.Tabs([
    dbc.Tab(label="Market Analysis", tab_id="market"),
    dbc.Tab(label="News Analysis", tab_id="news"),
    # ... autres tabs
])
```

**Content:** Markdown rendering des rapports agents

#### decision_panel.py

**Final Decision Display:**
- Recommendation (BUY/HOLD/SELL)
- Justification
- Entry/Target/Stop levels
- Risk/Reward ratio
- Execute button

#### prompt_modal.py

**Prompt Viewer:**
- Modal affichant prompts envoyés aux LLMs
- Utile pour debugging
- Syntax highlighting
- Copy to clipboard

### 7. utils/ - Utilities

#### charts.py

**Fonctions:**
- `create_candlestick_chart(df)` - Crée graphique chandelier
- `add_indicator_overlay(fig, indicator_data)` - Ajoute indicateur
- `create_volume_subplot(df)` - Crée subplot volume

**Plotly Configuration:**
```python
fig = go.Figure(data=[go.Candlestick(
    x=df.index,
    open=df['Open'],
    high=df['High'],
    low=df['Low'],
    close=df['Close']
)])
```

#### market_hours.py

**Fonctions:**
- `is_market_open()` - Vérifie si marché ouvert
- `get_next_market_open()` - Prochaine ouverture
- `is_extended_hours()` - Heures étendues actives

**Support:**
- NYSE/NASDAQ hours
- Holidays detection
- Pre-market / After-hours

#### storage.py

**LocalStorage Interface:**
- `save_analysis_history(results)` - Sauvegarde historique
- `load_analysis_history()` - Charge historique
- `clear_storage()` - Nettoie storage

**Format:** JSON serialization

#### prompt_capture.py

**Fonction:** `capture_agent_prompt(report_type, prompt_content, symbol)`

**Stockage:**
- In-memory cache
- File export optionnel
- Integration avec prompt_modal

## State Flow

```
User Input → Control Callbacks → AnalysisRunner → TradingAgentsGraph
    ↓
AppState Updates (threaded) → Status Callbacks → UI Updates
    ↓
Results Storage → Report Callbacks → Display
    ↓
Final Decision → Trading Callbacks → Alpaca Execution
```

## Dash Callbacks Pattern

**Input/Output/State:**
```python
@app.callback(
    Output('component-id', 'property'),    # What to update
    Input('trigger-id', 'property'),       # What triggers
    State('state-id', 'property'),         # Additional data
    prevent_initial_call=True
)
def callback_function(input_val, state_val):
    # Logic
    return output_val
```

**Multiple Outputs:**
```python
@app.callback(
    [Output('out1', 'prop'), Output('out2', 'prop')],
    Input('trigger', 'click')
)
def multi_output(click):
    return val1, val2
```

## Styling

### assets/custom.css

**Dark Theme:**
- Background: #1e1e1e
- Text: #e0e0e0
- Cards: Bootstrap darkly theme

**Responsive:**
- Mobile-first design
- Breakpoints: sm, md, lg, xl

### utils/styles.py

**Constants:**
```python
COLORS = {
    'success': '#28a745',
    'warning': '#ffc107',
    'danger': '#dc3545',
    'info': '#17a2b8'
}

CARD_STYLE = {
    'margin': '10px',
    'padding': '15px',
    'border-radius': '5px'
}
```

## Performance Optimizations

1. **Callback Prevention:** `prevent_initial_call=True`
2. **Interval Updates:** Polling limité à 1000ms
3. **Lazy Loading:** Charts rendus uniquement si visibles
4. **Caching:** Analysis results cachés
5. **Threading:** Analysis en background thread

## Dependencies

- **dash** >= 3.0.0
- **dash-bootstrap-components** >= 2.0.0
- **plotly** >= 5.18.0
- **flask** >= 3.0.0
- **pandas** (data manipulation)

## Running the Web UI

**Commande:**
```bash
python run_webui_dash.py [--port 7860] [--debug] [--share]
```

**Options:**
- `--port`: Port personnalisé (default: 7860)
- `--debug`: Mode debug avec hot reload
- `--share`: Crée lien public (Gradio-style)
- `--server-name`: Bind address (default: 127.0.0.1)
- `--max-threads`: Max threads (default: 40)

**Access:** http://localhost:7860

## Extension Points

Pour ajouter une nouvelle feature:

1. **Component:** Créer dans `components/`
2. **Callback:** Ajouter dans `callbacks/`
3. **Register:** Dans `app_dash.py`
4. **Layout:** Intégrer dans `layout.py`
5. **State:** Étendre `AppState` si nécessaire
