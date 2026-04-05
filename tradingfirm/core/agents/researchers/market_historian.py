"""Market Historian agent.

The veteran of the firm. Provides factual historical context to the investment
debate by querying the temporal knowledge graph. Does NOT take sides — presents
what actually happened in similar past situations and lets others draw conclusions.

Participates in the debate after Bull and Bear have spoken:
  Bull argues FOR → Bear argues AGAINST → Historian says "Here's what happened before"
"""


def create_market_historian(llm, graph_client):
    """Create a market historian node for LangGraph.

    Args:
        llm: Quick-thinking LLM (Haiku).
        graph_client: TemporalGraphClient for Neo4j queries.
                      If None, historian returns a graceful "no data" message.
    """

    def historian_node(state) -> dict:
        investment_debate_state = state["investment_debate_state"]
        history = investment_debate_state.get("history", "")
        historian_history = investment_debate_state.get("historian_history", "")

        company = state["company_of_interest"]
        trade_date = state["trade_date"]

        market_report = state["market_report"]
        sentiment_report = state["sentiment_report"]
        news_report = state["news_report"]
        fundamentals_report = state["fundamentals_report"]

        # ── Graceful degradation when graph is unavailable ────────────

        if graph_client is None:
            fallback = (
                "Market Historian: No historical knowledge graph is available. "
                "Unable to provide historical precedent analysis for this debate. "
                "Proceeding without cycle context."
            )
            new_state = {
                "history": history + "\n" + fallback,
                "bull_history": investment_debate_state.get("bull_history", ""),
                "bear_history": investment_debate_state.get("bear_history", ""),
                "historian_history": historian_history + "\n" + fallback,
                "current_response": fallback,
                "count": investment_debate_state["count"] + 1,
                "judge_decision": investment_debate_state.get("judge_decision", ""),
            }
            return {"investment_debate_state": new_state}

        # ── Step 1: Extract current conditions from analyst reports ───

        conditions = graph_client.extract_current_conditions(
            market_report, sentiment_report, news_report, fundamentals_report
        )

        # ── Step 2: Query graph for historical precedents ─────────────

        precedents = graph_client.find_similar_conditions(
            symbol=company, conditions=conditions, max_results=5
        )

        # ── Step 3: Get recent events affecting this stock ────────────

        recent_events = graph_client.get_recent_events(symbol=company, days_back=30)

        # ── Step 4: Get base rates for active event types ─────────────

        event_stats = graph_client.get_event_outcome_stats(recent_events)

        # ── Step 5: Get market regime context ─────────────────────────

        current_regime = graph_client.get_current_regime()
        regime_stats = graph_client.get_regime_performance_stats(
            symbol=company, regime_type=current_regime.get("type", "unknown")
        )

        # ── Step 6: Format data for LLM ──────────────────────────────

        precedent_text = _format_precedents(precedents)
        event_text = _format_event_stats(event_stats)
        regime_text = _format_regime(current_regime, regime_stats)

        prompt = f"""You are the Market Historian — the most experienced member of this research firm.
You have seen many market cycles. You are neutral and fact-based. You do NOT take sides.
You do NOT recommend buy, sell, or hold. You present what has happened before in similar
situations and let the bull, bear, and judge draw their own conclusions.

STOCK: {company} | DATE: {trade_date}

CURRENT DEBATE:
{history}

ANALYST REPORTS (excerpts):
Technical: {market_report[:500]}
Sentiment: {sentiment_report[:300]}
News: {news_report[:300]}
Fundamentals: {fundamentals_report[:300]}

═══ DATA FROM THE KNOWLEDGE GRAPH ═══

SIMILAR PAST CONDITIONS:
{precedent_text}

EVENT OUTCOME BASE RATES:
{event_text}

MARKET REGIME CONTEXT:
{regime_text}

═══ YOUR TASK ═══

1. SIMILAR PAST SITUATIONS: Describe 2-3 historical situations most similar to
   current conditions. For each, state what happened next (5-day and 20-day returns).
   Include dates and percentage moves.

2. EVENT PATTERN RECOGNITION: For the active events affecting this stock, what has
   historically followed similar events? Provide base rates (e.g., "In 7 of 10 past
   rate cuts, banking stocks rallied 5-8% within 2 weeks").

3. REGIME CONTEXT: How has this stock typically performed during similar market regimes?
   What is the base rate of success for swing trades in this regime type?

4. CAUTIONARY PRECEDENTS: Name 1-2 situations where conditions looked similar but the
   outcome was the opposite of what was expected. What was different?

5. STATISTICAL SUMMARY:
   - P(positive 5d return | current conditions): X%
   - P(positive 20d return | current conditions): X%
   - Median 5d return in similar conditions: X%
   - Median 20d return in similar conditions: X%

Be precise with dates, numbers, and percentages. Do NOT editorialize or recommend.
If the graph data is sparse, say so honestly — don't fabricate statistics.
Keep to 400 words max."""

        response = llm.invoke(prompt)
        historian_response = f"Market Historian: {response.content}"

        new_state = {
            "history": history + "\n" + historian_response,
            "bull_history": investment_debate_state.get("bull_history", ""),
            "bear_history": investment_debate_state.get("bear_history", ""),
            "historian_history": historian_history + "\n" + historian_response,
            "current_response": historian_response,
            "count": investment_debate_state["count"] + 1,
            "judge_decision": investment_debate_state.get("judge_decision", ""),
        }

        return {"investment_debate_state": new_state}

    return historian_node


def _format_precedents(precedents: list[dict]) -> str:
    """Format precedent query results for the LLM prompt."""
    if not precedents:
        return "No sufficiently similar historical conditions found in the graph."

    lines = []
    for i, p in enumerate(precedents, 1):
        date_str = str(p.get("date", "unknown"))[:10]
        similarity = p.get("similarity", 0)

        # Format outcomes
        outcomes = p.get("outcomes", [])
        outcome_parts = []
        for o in outcomes:
            if isinstance(o, dict) and o.get("days") and o.get("return_pct") is not None:
                outcome_parts.append(f"{o['days']}d: {o['return_pct']:+.1f}%")
        outcome_str = ", ".join(outcome_parts) if outcome_parts else "outcomes unknown"

        lines.append(
            f"{i}. Date: {date_str} | Similarity: {similarity:.0%}\n"
            f"   Conditions: RSI={p.get('rsi', '?')}, Trend={p.get('trend', '?')}, "
            f"FII={p.get('fii_flow', '?')}, Crude={p.get('crude_level', '?')}\n"
            f"   What happened next: {outcome_str}"
        )

    return "\n".join(lines)


def _format_event_stats(event_stats: list[dict]) -> str:
    """Format event outcome statistics for the LLM prompt."""
    if not event_stats:
        return "No event outcome data available in the graph."

    lines = []
    for es in event_stats:
        et = es.get("event_type", "unknown")
        occ = es.get("occurrences", 0)
        horizons = es.get("horizons", {})

        horizon_parts = []
        for h, stats in sorted(horizons.items()):
            avg_r = stats.get("avg_return", 0)
            pos_rate = stats.get("positive_rate", 0)
            horizon_parts.append(
                f"{h}d: avg {avg_r:+.1f}%, positive {pos_rate:.0%} of the time"
            )

        lines.append(
            f"Event: {et} ({occ} historical occurrences)\n"
            f"  {' | '.join(horizon_parts)}"
        )

    return "\n".join(lines)


def _format_regime(current_regime: dict, regime_stats: dict | None) -> str:
    """Format regime context for the LLM prompt."""
    regime_type = current_regime.get("type", "unknown")
    start = str(current_regime.get("start_date", "unknown"))[:10]
    desc = current_regime.get("description", "")

    text = f"Current regime: {regime_type} (since {start})"
    if desc:
        text += f" — {desc}"

    if regime_stats:
        text += (
            f"\nHistorical performance in {regime_type} regimes:\n"
            f"  Avg 20d return: {regime_stats.get('avg_20d_return', 0):+.1f}%\n"
            f"  Win rate (20d): {regime_stats.get('win_rate_20d', 0):.0%}\n"
            f"  Best 20d: {regime_stats.get('best_20d', 0):+.1f}% | "
            f"Worst 20d: {regime_stats.get('worst_20d', 0):+.1f}%\n"
            f"  Sample size: {regime_stats.get('sample_size', 0)}"
        )
    else:
        text += "\n  No performance data available for this regime type."

    return text
