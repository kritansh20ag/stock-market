"""Analysis API routes — triggers the multi-agent pipeline."""

import uuid
import threading
from datetime import date
from typing import Dict

from fastapi import APIRouter, HTTPException

from tradingfirm.api.schemas import AnalyzeRequest, AnalyzeResponse

router = APIRouter(prefix="/api/analyze", tags=["analyze"])

# In-memory task store. In production, use Redis or a database.
_tasks: Dict[str, dict] = {}


def _run_analysis(task_id: str, symbol: str):
    """Run the full analysis pipeline in a background thread."""
    try:
        _tasks[task_id]["status"] = "running"
        _tasks[task_id]["progress"] = "Initializing AI research team..."

        from tradingfirm.config import load_config
        from tradingfirm.core.graph.trading_graph import TradingAgentsGraph

        config = load_config()
        ta = TradingAgentsGraph(config=config, debug=False)

        today = date.today().isoformat()
        final_state, decision = ta.propagate(symbol, today)

        _tasks[task_id].update(
            {
                "status": "complete",
                "progress": "Analysis complete",
                "symbol": symbol,
                "trade_date": today,
                "analyst_reports": {
                    "market": final_state.get("market_report", ""),
                    "sentiment": final_state.get("sentiment_report", ""),
                    "news": final_state.get("news_report", ""),
                    "fundamentals": final_state.get("fundamentals_report", ""),
                },
                "debate": {
                    "bull_history": final_state.get("investment_debate_state", {}).get(
                        "bull_history", ""
                    ),
                    "bear_history": final_state.get("investment_debate_state", {}).get(
                        "bear_history", ""
                    ),
                    "historian_history": final_state.get(
                        "investment_debate_state", {}
                    ).get("historian_history", ""),
                    "full_history": final_state.get("investment_debate_state", {}).get(
                        "history", ""
                    ),
                    "judge_decision": final_state.get(
                        "investment_debate_state", {}
                    ).get("judge_decision", ""),
                },
                "trader_plan": final_state.get("trader_investment_plan", ""),
                "risk_debate": final_state.get("risk_debate_state", {}).get(
                    "history", ""
                ),
                "decision": decision,
            }
        )

    except Exception as e:
        _tasks[task_id].update(
            {
                "status": "error",
                "progress": f"Analysis failed: {str(e)}",
            }
        )


@router.post("", response_model=AnalyzeResponse)
async def start_analysis(req: AnalyzeRequest):
    """Start a new analysis task. Returns task_id for polling."""
    task_id = str(uuid.uuid4())

    _tasks[task_id] = {
        "status": "queued",
        "symbol": req.symbol,
        "progress": "Queued for analysis...",
    }

    # Run in background thread
    thread = threading.Thread(target=_run_analysis, args=(task_id, req.symbol))
    thread.daemon = True
    thread.start()

    return AnalyzeResponse(task_id=task_id)


@router.get("/{task_id}")
async def get_analysis(task_id: str):
    """Poll for analysis results."""
    if task_id not in _tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    return _tasks[task_id]
