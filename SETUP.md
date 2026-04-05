# Trading Companion — Setup Guide

## Prerequisites

| Requirement | Version | Check |
|-------------|---------|-------|
| Python | 3.11+ | `python3 --version` |
| Node.js | 18+ | `node --version` |
| npm | 9+ | `npm --version` |
| Git | any | `git --version` |

## 1. Clone & Enter Project

```bash
git clone <your-repo-url>
cd stock-market
```

## 2. Backend Setup

### Create virtual environment

```bash
python3 -m venv tradingfirm/.venv
source tradingfirm/.venv/bin/activate    # macOS/Linux
# tradingfirm\.venv\Scripts\activate     # Windows
```

### Install dependencies

```bash
pip install -r tradingfirm/requirements.txt
```

### Configure environment variables

```bash
cp tradingfirm/.env.example tradingfirm/.env
```

Edit `tradingfirm/.env` and add your keys:

```env
# REQUIRED — get from https://console.anthropic.com
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx

# OPTIONAL — Neo4j Knowledge Graph (for Market Historian)
# Sign up free at https://neo4j.com/cloud/aura-free/
NEO4J_URI=neo4j+s://xxxxx.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password

# OPTIONAL — Override default models
# TRADINGFIRM_LLM_PROVIDER=anthropic
# TRADINGFIRM_DEEP_MODEL=claude-sonnet-4-6
# TRADINGFIRM_QUICK_MODEL=claude-haiku-4-5-20251001

# OPTIONAL — Debate rounds (default: 1)
# TRADINGFIRM_MAX_DEBATE_ROUNDS=1
# TRADINGFIRM_MAX_RISK_ROUNDS=1
```

### Verify backend works

```bash
source tradingfirm/.venv/bin/activate
python3 -c "from tradingfirm.core.graph.trading_graph import TradingAgentsGraph; print('Backend OK')"
```

## 3. Frontend Setup

```bash
cd frontend
npm install
cd ..
```

## 4. Running the Application

You need **two terminals** running simultaneously:

### Terminal 1 — Backend API (port 8000)

```bash
source tradingfirm/.venv/bin/activate
uvicorn tradingfirm.api.main:app --reload --port 8000
```

Verify: open http://localhost:8000/api/health — should return `{"status": "ok"}`

### Terminal 2 — Frontend (port 3000)

```bash
cd frontend
npm run dev
```

Open http://localhost:3000 — you should see the Trading Companion dashboard.

## 5. Using the Application

### Web Dashboard

1. Go to http://localhost:3000
2. Search for a stock (e.g., "TCS") or browse by index category
3. Click a stock to start AI analysis (~40 seconds)
4. View: analyst reports, bull/bear/historian debate, final verdict
5. Click "Download PDF Report" for a full analysis document

### CLI (Alternative)

Run analysis directly from the terminal:

```bash
source tradingfirm/.venv/bin/activate

# Basic analysis
python -m tradingfirm.main --symbol TCS.NS --date 2026-04-05

# Debug mode (shows each agent's output)
python -m tradingfirm.main --symbol TCS.NS --debug

# Select specific analysts
python -m tradingfirm.main --symbol TCS.NS --analysts market fundamentals
```

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/stocks` | List all stocks |
| GET | `/api/stocks?index=nifty200` | Filter by index |
| GET | `/api/stocks/search?q=tcs` | Search stocks |
| POST | `/api/analyze` | Start analysis (body: `{"symbol": "TCS.NS"}`) |
| GET | `/api/analyze/{task_id}` | Poll analysis status |
| GET | `/api/report/{symbol}/pdf` | Download PDF report |
| GET | `/docs` | Swagger API docs |

## 6. Optional: Neo4j Knowledge Graph

The Market Historian agent uses a temporal knowledge graph for historical pattern recognition. Without it, the system still works — the Historian just reports "no data available."

### Setup Neo4j Aura (Free Cloud)

1. Go to https://neo4j.com/cloud/aura-free/
2. Create a free instance (200K nodes, 400K relationships)
3. Copy the connection URI, username, and password
4. Add to your `.env`:

```env
NEO4J_URI=neo4j+s://xxxxxxxx.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_aura_password
```

5. Restart the backend — it will auto-create the graph schema on first connection.

### Seed Historical Data

```bash
source tradingfirm/.venv/bin/activate
python3 -c "
from tradingfirm.config import load_config
from tradingfirm.core.knowledge_graph.ingestion import DailyIngestionPipeline
from tradingfirm.core.llm_clients import create_llm_client
from neo4j import GraphDatabase

config = load_config()
driver = GraphDatabase.driver(config['neo4j_uri'], auth=(config['neo4j_user'], config['neo4j_password']))
llm = create_llm_client(config['llm_provider'], config['quick_think_llm']).get_llm()

pipeline = DailyIngestionPipeline(llm, driver)
pipeline.run_daily(['TCS.NS', 'RELIANCE.NS', 'HDFCBANK.NS'])
"
```

## Project Structure

```
stock-market/
├── frontend/                     # Next.js dashboard (Trading Companion UI)
│   ├── src/
│   │   ├── app/                  # Pages (home, analyze/[symbol])
│   │   ├── components/           # React components
│   │   │   ├── analysis/         # DebateTranscript, DecisionCard, AnalystReport
│   │   │   ├── layout/           # Header
│   │   │   └── stock/            # StockSearch, IndexBrowser
│   │   ├── hooks/                # useAnalysis
│   │   └── lib/                  # types.ts, api.ts
│   └── package.json
│
├── tradingfirm/                  # Python backend
│   ├── api/                      # FastAPI routes + PDF generator
│   │   ├── routes/               # stocks, analyze, report
│   │   └── pdf/                  # PDF report generator (ReportLab)
│   │
│   ├── core/                     # Multi-agent trading engine
│   │   ├── agents/
│   │   │   ├── analysts/         # 4 analysts: technical, fundamental, news, sentiment
│   │   │   ├── researchers/      # bull, bear, market_historian
│   │   │   ├── managers/         # research_manager, portfolio_manager
│   │   │   ├── risk_mgmt/        # aggressive, conservative, neutral
│   │   │   └── trader/           # trader
│   │   ├── graph/                # LangGraph orchestration
│   │   ├── knowledge_graph/      # Neo4j temporal graph (Market Historian's brain)
│   │   ├── dataflows/            # Data vendor abstraction (yFinance default)
│   │   └── llm_clients/          # LLM provider factory (Claude/OpenAI)
│   │
│   ├── config.py                 # Config loader
│   ├── default_config.py         # Default settings
│   ├── main.py                   # CLI entry point
│   └── requirements.txt          # Python dependencies
│
└── SETUP.md                      # This file
```

## Analysis Pipeline

When you analyze a stock, this is what happens:

```
1. Technical Analyst   ─┐
2. Fundamental Analyst  ├─ 4 analysts gather data using tools (yFinance)
3. News Analyst         │
4. Sentiment Analyst   ─┘
                        ↓
5. Bull Researcher      ─ argues FOR the trade
6. Bear Researcher      ─ argues AGAINST the trade
7. Market Historian     ─ provides historical precedent (from Neo4j graph)
                        ↓
8. Research Manager     ─ judges the debate, picks a side (deep LLM)
                        ↓
9. Trader               ─ creates concrete trade plan (entry/SL/target)
                        ↓
10. Aggressive Analyst  ─┐
11. Conservative Analyst ├─ risk debate
12. Neutral Analyst     ─┘
                        ↓
13. Portfolio Manager   ─ FINAL DECISION (deep LLM)
```

**LLM Usage:**
- Analysts, researchers, trader, risk debaters → Claude Haiku (fast, cheap)
- Research Manager, Portfolio Manager → Claude Sonnet (deep reasoning)
- ~14-18 LLM calls per stock analysis

## Troubleshooting

### "No module named tradingfirm"
Make sure you're in the `stock-market/` root directory and the venv is activated:
```bash
cd /path/to/stock-market
source tradingfirm/.venv/bin/activate
```

### "ANTHROPIC_API_KEY not set"
Create the `.env` file inside `tradingfirm/`:
```bash
cp tradingfirm/.env.example tradingfirm/.env
# Edit and add your key
```

### Frontend can't connect to backend
Make sure the backend is running on port 8000:
```bash
curl http://localhost:8000/api/health
```

### Analysis takes too long
Each analysis runs ~14-18 LLM calls. With Claude Haiku + Sonnet this takes ~40 seconds. You can reduce by lowering debate rounds:
```env
TRADINGFIRM_MAX_DEBATE_ROUNDS=1
TRADINGFIRM_MAX_RISK_ROUNDS=1
```

### Neo4j connection failed
The system works without Neo4j — the Market Historian just reports "no data available." If you want to enable it, check your `.env` has correct `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`.
