# AlpacaTradingAgent - Development Guide

## Prerequisites

### Required Software
- **Python:** 3.10 or higher
- **pip:** Latest version
- **git:** For version control
- **conda** (recommended) or venv

### Required API Keys

See `env.sample` for complete list:

1. **OpenAI API Key** (Required)
   - Get from: https://platform.openai.com/api-keys
   - Used for: All LLM agent reasoning

2. **Alpaca API Keys** (Required for trading)
   - Get from: https://app.alpaca.markets/signup
   - Includes: API Key + Secret Key
   - Modes: Paper trading (testing) or Live trading

3. **Finnhub API Key** (Required for stock news)
   - Get from: https://finnhub.io/register

4. **FRED API Key** (Required for macro analysis)
   - Get from: https://fred.stlouisfed.org/docs/api/api_key.html

5. **CoinDesk API Key** (Optional for crypto news)
   - Get from: https://www.cryptocompare.com/cryptopian/api-keys

6. **Twitter Bearer Token** (Optional)
   - Get from: https://developer.twitter.com/
   - Falls back to web scraping if not provided

## Installation

### 1. Clone Repository

```bash
git clone https://github.com/TauricResearch/TradingAgents.git
cd TradingAgents
```

### 2. Create Virtual Environment

**Using Conda (Recommended):**
```bash
conda create -n alpacatradingagent python=3.13
conda activate alpacatradingagent
```

**Using venv:**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Alternative:** Install as package
```bash
pip install -e .
```

### 4. Configure Environment

```bash
cp env.sample .env
```

Edit `.env` with your API keys:

```bash
# Required
OPENAI_API_KEY=sk-...
ALPACA_API_KEY=PK...
ALPACA_SECRET_KEY=...
ALPACA_USE_PAPER=True  # Set to False for live trading
FINNHUB_API_KEY=...
FRED_API_KEY=...

# Optional
COINDESK_API_KEY=...
TWITTER_BEARER_TOKEN=...
```

## Running the Application

### Web UI (Recommended)

**Standard Mode:**
```bash
python run_webui_dash.py
```

**Debug Mode:**
```bash
python run_webui_dash_debug.py
```

**Custom Port:**
```bash
python run_webui_dash.py --port 8080
```

**Public Access:**
```bash
python run_webui_dash.py --share
```

**All Options:**
```bash
python run_webui_dash.py \
  --port 7860 \
  --debug \
  --share \
  --server-name 0.0.0.0 \
  --max-threads 40
```

Access at: **http://localhost:7860**

### CLI Interface

```bash
python -m cli.main
```

**Features:**
- Interactive prompts
- Multi-symbol support
- Progress visualization
- CSV export

### Docker Deployment

**Build Image:**
```bash
docker build -t alpacatradingagent .
```

**Run Container:**
```bash
docker-compose up
```

**Custom Configuration:**
```bash
docker run -p 7860:7860 \
  -e OPENAI_API_KEY=sk-... \
  -e ALPACA_API_KEY=PK... \
  -e ALPACA_SECRET_KEY=... \
  -v $(pwd)/data:/app/data \
  alpacatradingagent
```

## Development Workflow

### Project Structure

```
tradingagents/     # Core package
webui/            # Web interface
cli/              # CLI interface
tests/            # Tests (if available)
docs/             # Documentation
```

### Code Style

- **Formatter:** Black (recommended)
- **Linter:** Flake8 or Ruff
- **Type Hints:** Encouraged but not enforced
- **Docstrings:** Google style

**Format Code:**
```bash
black tradingagents/ webui/ cli/
```

**Lint Code:**
```bash
flake8 tradingagents/ webui/ cli/
```

### Running Tests

```bash
pytest tests/
```

**With Coverage:**
```bash
pytest --cov=tradingagents tests/
```

### Development Mode

**Install in editable mode:**
```bash
pip install -e .
```

**Hot Reload (Web UI):**
```bash
python run_webui_dash_debug.py
```

Changes to Python files auto-reload the server.

## Configuration

### default_config.py

Main configuration file:

```python
DEFAULT_CONFIG = {
    # LLM settings
    "deep_think_llm": "o3-mini",        # Complex reasoning
    "quick_think_llm": "gpt-4o-mini",   # Fast operations
    
    # Debate settings
    "max_debate_rounds": 4,             # Bull/Bear debate loops
    "max_risk_discuss_rounds": 3,       # Risk discussion loops
    "max_recur_limit": 200,             # Max recursion
    
    # Trading settings
    "allow_shorts": False,              # False=Investment, True=Trading mode
    "online_tools": True,               # Use live data
    "auto_execute_trades": False,       # Manual approval required
    
    # Paths
    "project_dir": os.path.abspath(...),
    "data_dir": "data/ScAI/FR1-data",
    "data_cache_dir": "dataflows/data_cache",
}
```

### Custom Configuration

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

# Override defaults
config = DEFAULT_CONFIG.copy()
config["deep_think_llm"] = "gpt-4o"
config["max_debate_rounds"] = 6
config["allow_shorts"] = True

# Initialize with custom config
ta = TradingAgentsGraph(debug=True, config=config)
```

## Debugging

### Enable Debug Mode

```python
ta = TradingAgentsGraph(debug=True, config=config)
```

**Outputs:**
- LLM calls
- Tool executions
- State transitions
- Timing information

### Capture LLM Prompts

Prompts are automatically captured by agents:

```python
from webui.utils.prompt_capture import capture_agent_prompt

# Prompts stored in memory
# View via UI: Prompt Viewer Modal
```

### View Tool Outputs

In Web UI:
- Click "Tool Outputs" button
- Inspect data returned by each tool

### ChromaDB Inspection

```python
from tradingagents.agents.utils.memory import FinancialSituationMemory

memory = FinancialSituationMemory("trader_memory")
memories = memory.get_all()
print(memories)
```

### Log Files

Logs written to:
- `dataflows/data_cache/` - Cached API responses
- Console output for real-time debugging

## Common Development Tasks

### Add New Analyst

1. Create file: `tradingagents/agents/analysts/my_analyst.py`

```python
def create_my_analyst(llm, toolkit):
    def my_analyst_node(state):
        # Implement analysis logic
        tools = [toolkit.get_some_data]
        
        # ... LLM chain setup ...
        
        return {
            "messages": [result],
            "my_report": result.content,
        }
    return my_analyst_node
```

2. Register in `graph/setup.py`:

```python
my_analyst = create_my_analyst(self.quick_thinking_llm, self.toolkit)
analyst_nodes["my_analyst"] = my_analyst
```

3. Add tool node in `trading_graph.py`:

```python
"my_analyst": ToolNode([self.toolkit.get_some_data])
```

4. Update `selected_analysts`:

```python
ta = TradingAgentsGraph(
    selected_analysts=["market", "news", "my_analyst"]
)
```

### Add New Data Source

1. Create file: `tradingagents/dataflows/newsource_utils.py`

```python
class NewSourceUtils:
    @staticmethod
    def get_data(symbol, date):
        # Implement API call
        return data
```

2. Add to Toolkit in `agents/utils/agent_utils.py`:

```python
@tool
def get_newsource_data(symbol: str, date: str) -> str:
    """Fetch data from NewSource API"""
    return NewSourceUtils.get_data(symbol, date)
```

3. Use in analyst:

```python
tools = [toolkit.get_newsource_data]
```

### Add New UI Component

1. Create file: `webui/components/my_component.py`

```python
def create_my_component():
    return dbc.Card([
        dbc.CardHeader("My Component"),
        dbc.CardBody([
            html.Div(id='my-output')
        ])
    ])
```

2. Add to layout in `webui/layout.py`:

```python
from webui.components.my_component import create_my_component

layout = dbc.Container([
    create_my_component(),
    # ... other components ...
])
```

3. Create callback in `webui/callbacks/my_callbacks.py`:

```python
@app.callback(
    Output('my-output', 'children'),
    Input('some-trigger', 'n_clicks')
)
def update_my_component(n_clicks):
    return "Updated content"
```

4. Register callback in `webui/app_dash.py`.

## Testing

### Unit Tests

```python
# tests/test_agent.py
from tradingagents.agents.analysts.market_analyst import create_market_analyst

def test_market_analyst():
    llm = MockLLM()
    toolkit = MockToolkit()
    analyst = create_market_analyst(llm, toolkit)
    
    state = {"ticker": "NVDA", "trade_date": "2024-05-10"}
    result = analyst(state)
    
    assert "market_report" in result
```

### Integration Tests

```python
# tests/test_integration.py
from tradingagents.graph.trading_graph import TradingAgentsGraph

def test_full_analysis():
    ta = TradingAgentsGraph(debug=True)
    _, decision = ta.propagate("NVDA", "2024-05-10")
    
    assert decision in ["BUY", "HOLD", "SELL"]
```

### Manual Testing

**Test Web UI:**
1. Start: `python run_webui_dash_debug.py`
2. Navigate to http://localhost:7860
3. Enter ticker: `NVDA`
4. Click "Start Analysis"
5. Verify reports display correctly

**Test CLI:**
```bash
python -m cli.main
# Follow prompts
```

## Troubleshooting

### Common Issues

**1. API Key Errors**
```
Error: OPENAI_API_KEY not found
```
Solution: Check `.env` file, ensure key is valid

**2. Alpaca Connection Failed**
```
Error: Failed to connect to Alpaca
```
Solution: Verify `ALPACA_API_KEY` and `ALPACA_SECRET_KEY`

**3. ChromaDB Issues**
```
Error: Cannot connect to ChromaDB
```
Solution: Delete `.chroma/` folder and restart

**4. Port Already in Use**
```
Error: Address already in use
```
Solution: Use different port: `--port 8080`

**5. Import Errors**
```
ModuleNotFoundError: No module named 'tradingagents'
```
Solution: Install in editable mode: `pip install -e .`

### Debug Checklist

- [ ] All API keys configured in `.env`
- [ ] Virtual environment activated
- [ ] Dependencies installed (`pip list`)
- [ ] No port conflicts
- [ ] ChromaDB accessible
- [ ] Internet connection (for APIs)
- [ ] Alpaca account active (for trading)

## Performance Tips

1. **Use Paper Trading:** Set `ALPACA_USE_PAPER=True` for testing
2. **Reduce Debate Rounds:** Lower `max_debate_rounds` for faster analysis
3. **Use Faster Models:** `gpt-4o-mini` instead of `o3-mini`
4. **Cache Data:** Enable caching in `dataflows/data_cache/`
5. **Limit Analysts:** Select fewer analysts for quicker results

## Contributing

See `README.md` for contribution guidelines.

**Quick Start:**
1. Fork repository
2. Create feature branch
3. Make changes
4. Run tests
5. Submit pull request

## Resources

- **Original Framework:** https://github.com/TauricResearch/TradingAgents
- **Alpaca API Docs:** https://docs.alpaca.markets/
- **LangChain Docs:** https://python.langchain.com/
- **LangGraph Docs:** https://langchain-ai.github.io/langgraph/
- **Dash Docs:** https://dash.plotly.com/
