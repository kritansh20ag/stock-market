"""Daily batch ingestion pipeline for the temporal knowledge graph.

Runs after market close. Fetches news for the full universe, extracts quads,
creates PriceSnapshot and Condition nodes, and back-fills outcome relationships.
"""

import uuid
from datetime import datetime, timedelta

from tradingfirm.core.dataflows import yfin_data
from tradingfirm.core.knowledge_graph.extraction import GraphExtractor


class DailyIngestionPipeline:
    """Orchestrates daily graph ingestion: news → quads → prices → conditions → outcomes."""

    def __init__(self, llm, neo4j_driver):
        self.extractor = GraphExtractor(llm, neo4j_driver)
        self.driver = neo4j_driver

    def run_daily(self, symbols: list[str], date: str = None):
        """Run the full daily ingestion pipeline.

        Args:
            symbols: List of stock symbols to process
            date: Date string (YYYY-MM-DD). Defaults to today.
        """
        date = date or datetime.now().strftime("%Y-%m-%d")

        print(f"[Ingestion] Starting for {len(symbols)} symbols on {date}")

        # Step 1: Fetch and ingest news
        news_count = self._ingest_news(symbols)
        print(f"[Ingestion] Extracted and ingested {news_count} quads from news")

        # Step 2: Create PriceSnapshot nodes
        price_count = self._ingest_price_snapshots(symbols)
        print(f"[Ingestion] Created {price_count} price snapshots")

        # Step 3: Create/update Condition nodes
        cond_count = self._ingest_conditions(symbols, date)
        print(f"[Ingestion] Created {cond_count} condition nodes")

        # Step 4: Back-fill FOLLOWED_BY_PRICE for past events
        outcome_count = self._backfill_outcomes(symbols, date)
        print(f"[Ingestion] Linked {outcome_count} event→outcome relationships")

        print(f"[Ingestion] Complete for {date}")

    def _ingest_news(self, symbols: list[str]) -> int:
        """Fetch news for all symbols and extract quads."""
        all_news = []
        for symbol in symbols:
            try:
                raw = yfin_data.get_news(symbol)
                # Parse the formatted text back into items
                # (In production, we'd use the raw yfinance news objects directly)
                if raw and "No recent news" not in raw:
                    all_news.append(
                        {
                            "headline": f"News digest for {symbol}",
                            "snippet": raw[:500],
                            "pub_date": datetime.now().strftime("%Y-%m-%d"),
                            "source": "yfinance",
                        }
                    )
            except Exception:
                continue

        if not all_news:
            return 0

        quads = self.extractor.extract_quads(all_news)
        self.extractor.ingest_quads(quads)
        return len(quads)

    def _ingest_price_snapshots(self, symbols: list[str]) -> int:
        """Create PriceSnapshot nodes from today's market data."""
        count = 0

        for symbol in symbols:
            try:
                indicators_text = yfin_data.get_indicators(symbol)
                if "No data" in indicators_text:
                    continue

                # Parse key values from the indicator text
                snapshot = self._parse_indicators(symbol, indicators_text)
                if snapshot:
                    self._write_price_snapshot(snapshot)
                    count += 1
            except Exception:
                continue

        return count

    def _parse_indicators(self, symbol: str, text: str) -> dict | None:
        """Parse indicator text output into a snapshot dict."""
        snapshot = {"symbol": symbol, "timestamp": datetime.now().isoformat()}

        for line in text.split("\n"):
            line = line.strip()
            if line.startswith("Price:"):
                try:
                    snapshot["close"] = float(line.split(":")[1].strip())
                except (ValueError, IndexError):
                    pass
            elif line.startswith("RSI(14):"):
                try:
                    snapshot["rsi_14"] = float(line.split(":")[1].strip().split()[0])
                except (ValueError, IndexError):
                    pass
            elif line.startswith("MACD:"):
                try:
                    # "MACD: 12.5 | Signal: 10.3 | Histogram: 2.2"
                    parts = line.split("|")
                    for part in parts:
                        if "Histogram" in part:
                            snapshot["macd_histogram"] = float(
                                part.split(":")[1].strip()
                            )
                except (ValueError, IndexError):
                    pass
            elif line.startswith("Volume Ratio:"):
                try:
                    snapshot["volume_ratio"] = float(
                        line.split(":")[1].strip().split("x")[0]
                    )
                except (ValueError, IndexError):
                    pass
            elif line.startswith("ATR(14):"):
                try:
                    snapshot["atr_14"] = float(line.split(":")[1].strip())
                except (ValueError, IndexError):
                    pass
            elif line.startswith("EMA Stack:"):
                snapshot["ema_stack"] = (
                    line.split(":")[1].strip().split()[0].lower()
                )

        if "close" in snapshot:
            return snapshot
        return None

    def _write_price_snapshot(self, snapshot: dict):
        """Write a PriceSnapshot node to Neo4j."""
        with self.driver.session() as session:
            session.run(
                """
                MERGE (c:Company {symbol: $symbol})
                WITH c
                CREATE (p:PriceSnapshot {
                    symbol: $symbol,
                    timestamp: datetime($timestamp),
                    close: $close,
                    rsi_14: $rsi_14,
                    macd_histogram: $macd_histogram,
                    volume_ratio: $volume_ratio,
                    ema_stack: $ema_stack,
                    atr_14: $atr_14
                })
                CREATE (p)-[:PRICE_OF]->(c)
                """,
                symbol=snapshot["symbol"],
                timestamp=snapshot.get("timestamp", datetime.now().isoformat()),
                close=snapshot.get("close", 0),
                rsi_14=snapshot.get("rsi_14", 50),
                macd_histogram=snapshot.get("macd_histogram", 0),
                volume_ratio=snapshot.get("volume_ratio", 1.0),
                ema_stack=snapshot.get("ema_stack", "mixed"),
                atr_14=snapshot.get("atr_14", 0),
            )

    def _ingest_conditions(self, symbols: list[str], date: str) -> int:
        """Create Condition nodes from today's indicator snapshots."""
        count = 0

        for symbol in symbols:
            try:
                indicators_text = yfin_data.get_indicators(symbol)
                if "No data" in indicators_text:
                    continue

                snapshot = self._parse_indicators(symbol, indicators_text)
                if not snapshot:
                    continue

                # Classify conditions into buckets
                rsi = snapshot.get("rsi_14", 50)
                rsi_bucket = (
                    "oversold" if rsi < 30 else "overbought" if rsi > 70 else "neutral"
                )
                ema_stack = snapshot.get("ema_stack", "mixed")
                trend = (
                    "up"
                    if ema_stack == "bullish"
                    else "down" if ema_stack == "bearish" else "sideways"
                )
                vol_ratio = snapshot.get("volume_ratio", 1.0)
                vol_regime = (
                    "low"
                    if vol_ratio < 0.7
                    else "high" if vol_ratio > 1.5 else "normal"
                )

                condition_id = f"{symbol}_{date}"

                with self.driver.session() as session:
                    session.run(
                        """
                        MERGE (c:Company {symbol: $symbol})
                        WITH c
                        MERGE (cond:Condition {condition_id: $condition_id})
                        ON CREATE SET
                            cond.timestamp = datetime($timestamp),
                            cond.rsi_bucket = $rsi_bucket,
                            cond.trend_direction = $trend,
                            cond.fii_flow_direction = $fii_flow,
                            cond.crude_level = $crude_level,
                            cond.volatility_regime = $vol_regime
                        MERGE (cond)-[:OBSERVED_FOR]->(c)
                        """,
                        symbol=symbol,
                        condition_id=condition_id,
                        timestamp=f"{date}T00:00:00",
                        rsi_bucket=rsi_bucket,
                        trend=trend,
                        fii_flow="neutral",  # TODO: integrate real FII data
                        crude_level="moderate",  # TODO: integrate crude price
                        vol_regime=vol_regime,
                    )
                    count += 1

            except Exception:
                continue

        return count

    def _backfill_outcomes(self, symbols: list[str], date: str) -> int:
        """Link past events to their price outcomes at 1, 5, 10, 20 day horizons.

        For each event that is N days old, compute the forward return and create
        a FOLLOWED_BY_PRICE relationship.
        """
        count = 0
        horizons = [1, 5, 10, 20]

        for horizon in horizons:
            lookback_date = (
                datetime.strptime(date, "%Y-%m-%d") - timedelta(days=horizon)
            ).strftime("%Y-%m-%d")

            query = """
            MATCH (e:Event)-[:AFFECTS]->(c:Company)
            WHERE date(e.timestamp) = date($lookback_date)
            MATCH (snap:PriceSnapshot)-[:PRICE_OF]->(c)
            WHERE date(snap.timestamp) = date($current_date)
            MATCH (snap_before:PriceSnapshot)-[:PRICE_OF]->(c)
            WHERE date(snap_before.timestamp) = date($lookback_date)
            WITH e, snap, snap_before,
                 (snap.close - snap_before.close) / snap_before.close * 100 AS return_pct
            MERGE (e)-[:FOLLOWED_BY_PRICE {
                symbol: snap.symbol,
                days_after: $horizon,
                return_pct: return_pct
            }]->(snap)
            RETURN count(*) AS linked
            """

            try:
                with self.driver.session() as session:
                    result = session.run(
                        query,
                        lookback_date=lookback_date,
                        current_date=date,
                        horizon=horizon,
                    )
                    record = result.single()
                    if record:
                        count += record["linked"]
            except Exception:
                continue

        return count
