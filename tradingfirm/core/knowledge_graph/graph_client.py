"""Temporal Graph Client — query interface for the Market Historian agent.

All Neo4j Cypher queries for finding historical precedents, event outcomes,
regime performance, and similar conditions.
"""

import json
from datetime import datetime, timedelta


class TemporalGraphClient:
    """Query interface between the Market Historian agent and Neo4j."""

    def __init__(self, neo4j_driver, llm=None):
        self.driver = neo4j_driver
        self.llm = llm  # Optional: for condition extraction from text reports

    def extract_current_conditions(
        self,
        market_report: str,
        sentiment_report: str,
        news_report: str,
        fundamentals_report: str,
    ) -> dict:
        """Use LLM to extract structured conditions from current analyst reports.

        Returns dict with: rsi_bucket, trend_direction, fii_flow_direction,
                          crude_level, volatility_regime
        """
        if not self.llm:
            return self._default_conditions()

        prompt = f"""Given these analyst reports, extract current market conditions as structured data.

TECHNICAL REPORT (excerpt):
{market_report[:800]}

SENTIMENT REPORT (excerpt):
{sentiment_report[:400]}

Extract these fields using EXACTLY these enum values:
{{
    "rsi_bucket": "oversold" | "neutral" | "overbought",
    "trend_direction": "up" | "down" | "sideways",
    "fii_flow_direction": "inflow" | "outflow" | "neutral",
    "crude_level": "low" | "moderate" | "high" | "spike",
    "volatility_regime": "low" | "normal" | "high" | "extreme"
}}

Return ONLY the JSON object, no other text."""

        try:
            response = self.llm.invoke(prompt)
            content = response.content.strip()
            if content.startswith("```"):
                content = content.split("\n", 1)[-1].rsplit("```", 1)[0]
            return json.loads(content)
        except Exception:
            return self._default_conditions()

    def find_similar_conditions(
        self, symbol: str, conditions: dict, max_results: int = 5
    ) -> list[dict]:
        """Find historical dates with similar market conditions for this symbol.

        Uses multi-dimensional matching weighted by similarity + temporal recency.
        """
        query = """
        MATCH (cond:Condition)-[:OBSERVED_FOR]->(c:Company {symbol: $symbol})
        WHERE cond.timestamp < datetime($current_date)
        WITH cond,
             (CASE WHEN cond.rsi_bucket = $rsi_bucket THEN 2 ELSE 0 END +
              CASE WHEN cond.trend_direction = $trend_direction THEN 2 ELSE 0 END +
              CASE WHEN cond.fii_flow_direction = $fii_flow THEN 1 ELSE 0 END +
              CASE WHEN cond.crude_level = $crude_level THEN 1 ELSE 0 END +
              CASE WHEN cond.volatility_regime = $vol_regime THEN 1 ELSE 0 END) AS match_score,
             exp(-0.693 * duration.inDays(cond.timestamp, datetime($current_date)).days / 365.0) AS recency
        WHERE match_score >= 3
        WITH cond, (match_score * 0.7 + recency * 0.3) AS final_score
        ORDER BY final_score DESC
        LIMIT $max_results
        OPTIONAL MATCH (cond)-[outcome:LED_TO_OUTCOME]->(snap:PriceSnapshot)
        RETURN cond.timestamp AS date,
               cond.rsi_bucket AS rsi,
               cond.trend_direction AS trend,
               cond.fii_flow_direction AS fii_flow,
               cond.crude_level AS crude_level,
               cond.volatility_regime AS volatility,
               final_score AS similarity,
               collect({days: outcome.days_forward, return_pct: outcome.return_pct,
                        outcome: outcome.outcome}) AS outcomes
        """

        try:
            with self.driver.session() as session:
                result = session.run(
                    query,
                    symbol=symbol,
                    current_date=datetime.now().isoformat(),
                    rsi_bucket=conditions.get("rsi_bucket", "neutral"),
                    trend_direction=conditions.get("trend_direction", "sideways"),
                    fii_flow=conditions.get("fii_flow_direction", "neutral"),
                    crude_level=conditions.get("crude_level", "moderate"),
                    vol_regime=conditions.get("volatility_regime", "normal"),
                    max_results=max_results,
                )
                return [dict(record) for record in result]
        except Exception:
            return []

    def get_recent_events(self, symbol: str, days_back: int = 30) -> list[dict]:
        """Get events affecting this stock in the last N days."""
        query = """
        MATCH (e:Event)-[a:AFFECTS]->(c:Company {symbol: $symbol})
        WHERE e.timestamp > datetime($cutoff)
        RETURN e.event_id AS event_id,
               e.type AS event_type,
               e.headline AS headline,
               e.description AS description,
               e.timestamp AS timestamp,
               e.sentiment_score AS sentiment,
               e.confidence AS confidence,
               a.impact_score AS impact
        ORDER BY e.timestamp DESC
        LIMIT 20
        """

        cutoff = (datetime.now() - timedelta(days=days_back)).isoformat()
        try:
            with self.driver.session() as session:
                result = session.run(query, symbol=symbol, cutoff=cutoff)
                return [dict(record) for record in result]
        except Exception:
            return []

    def get_event_outcome_stats(self, events: list[dict]) -> list[dict]:
        """For each event type, compute historical outcome base rates.

        Returns stats like: "In 7/10 past rate_cuts, positive 5d return"
        """
        event_types = list({e.get("event_type", "other") for e in events})

        if not event_types:
            return []

        query = """
        UNWIND $event_types AS et
        MATCH (e:Event {type: et})-[fp:FOLLOWED_BY_PRICE]->(p:PriceSnapshot)
        WITH et, fp.days_after AS horizon, collect(fp.return_pct) AS returns
        WITH et, horizon, returns,
             size(returns) AS n,
             reduce(s = 0.0, r IN returns | s + r) / size(returns) AS avg_return,
             size([r IN returns WHERE r > 0]) AS positive_count
        RETURN et AS event_type,
               horizon,
               n AS occurrences,
               avg_return,
               positive_count * 1.0 / n AS positive_rate
        ORDER BY et, horizon
        """

        try:
            with self.driver.session() as session:
                result = session.run(query, event_types=event_types)
                records = [dict(r) for r in result]

            # Group by event_type
            stats = {}
            for r in records:
                et = r["event_type"]
                if et not in stats:
                    stats[et] = {"event_type": et, "occurrences": 0, "horizons": {}}
                stats[et]["occurrences"] = max(
                    stats[et]["occurrences"], r["occurrences"]
                )
                stats[et]["horizons"][r["horizon"]] = {
                    "avg_return": r["avg_return"],
                    "positive_rate": r["positive_rate"],
                }
            return list(stats.values())
        except Exception:
            return []

    def get_current_regime(self) -> dict:
        """Get the current (active) market regime."""
        query = """
        MATCH (r:MarketRegime)
        WHERE r.end_date IS NULL
        RETURN r.regime_id AS regime_id,
               r.type AS type,
               r.start_date AS start_date,
               r.description AS description
        LIMIT 1
        """

        try:
            with self.driver.session() as session:
                result = session.run(query)
                record = result.single()
                if record:
                    return dict(record)
        except Exception:
            pass

        return {"type": "unknown", "start_date": None, "description": "No regime data"}

    def get_regime_performance_stats(
        self, symbol: str, regime_type: str
    ) -> dict | None:
        """Get how this stock performs during a given market regime type."""
        query = """
        MATCH (r:MarketRegime {type: $regime_type})
        MATCH (snap:PriceSnapshot {symbol: $symbol})-[:RECORDED_DURING]->(r)
        WITH snap ORDER BY snap.timestamp
        WITH collect(snap.close) AS prices
        WHERE size(prices) > 20
        UNWIND range(0, size(prices) - 21) AS i
        WITH prices[i] AS entry, prices[i + 20] AS exit
        WITH (exit - entry) / entry * 100.0 AS return_20d
        RETURN avg(return_20d) AS avg_20d_return,
               count(*) AS sample_size,
               size(collect(CASE WHEN return_20d > 0 THEN 1 END)) * 1.0 / count(*) AS win_rate_20d,
               min(return_20d) AS worst_20d,
               max(return_20d) AS best_20d
        """

        try:
            with self.driver.session() as session:
                result = session.run(
                    query, symbol=symbol, regime_type=regime_type
                )
                record = result.single()
                if record and record["sample_size"] > 0:
                    return dict(record)
        except Exception:
            pass

        return None

    def _default_conditions(self) -> dict:
        """Return default conditions when LLM extraction fails."""
        return {
            "rsi_bucket": "neutral",
            "trend_direction": "sideways",
            "fii_flow_direction": "neutral",
            "crude_level": "moderate",
            "volatility_regime": "normal",
        }
