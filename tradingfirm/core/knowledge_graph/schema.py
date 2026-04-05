"""Neo4j schema DDL — constraints and indexes for the temporal knowledge graph.

Node types: Company, Sector, Index, MacroIndicator, Event, PriceSnapshot,
            MarketRegime, Condition
"""


def ensure_schema(driver):
    """Create all constraints and indexes if they don't exist.

    Safe to call multiple times — all statements use IF NOT EXISTS.
    """
    statements = [
        # Uniqueness constraints
        "CREATE CONSTRAINT company_symbol IF NOT EXISTS FOR (c:Company) REQUIRE c.symbol IS UNIQUE",
        "CREATE CONSTRAINT event_id IF NOT EXISTS FOR (e:Event) REQUIRE e.event_id IS UNIQUE",
        "CREATE CONSTRAINT condition_id IF NOT EXISTS FOR (c:Condition) REQUIRE c.condition_id IS UNIQUE",
        "CREATE CONSTRAINT regime_id IF NOT EXISTS FOR (r:MarketRegime) REQUIRE r.regime_id IS UNIQUE",
        "CREATE CONSTRAINT sector_name IF NOT EXISTS FOR (s:Sector) REQUIRE s.name IS UNIQUE",
        "CREATE CONSTRAINT index_symbol IF NOT EXISTS FOR (i:Index) REQUIRE i.symbol IS UNIQUE",
        "CREATE CONSTRAINT macro_name IF NOT EXISTS FOR (m:MacroIndicator) REQUIRE m.name IS UNIQUE",
        # Performance indexes
        "CREATE INDEX event_timestamp IF NOT EXISTS FOR (e:Event) ON (e.timestamp)",
        "CREATE INDEX event_type IF NOT EXISTS FOR (e:Event) ON (e.type)",
        "CREATE INDEX price_symbol IF NOT EXISTS FOR (p:PriceSnapshot) ON (p.symbol)",
        "CREATE INDEX price_timestamp IF NOT EXISTS FOR (p:PriceSnapshot) ON (p.timestamp)",
        "CREATE INDEX condition_timestamp IF NOT EXISTS FOR (c:Condition) ON (c.timestamp)",
        "CREATE INDEX condition_rsi IF NOT EXISTS FOR (c:Condition) ON (c.rsi_bucket)",
        "CREATE INDEX regime_type IF NOT EXISTS FOR (r:MarketRegime) ON (r.type)",
    ]

    with driver.session() as session:
        for stmt in statements:
            session.run(stmt)


def get_schema_info() -> str:
    """Return a human-readable description of the graph schema."""
    return """
NODES:
  (:Company {symbol, name, sector, industry, market_cap_bucket})
  (:Sector {name, index_symbol})
  (:Index {symbol, name})
  (:MacroIndicator {name, category})
  (:Event {event_id, type, headline, description, timestamp, source, confidence, sentiment_score})
  (:PriceSnapshot {symbol, timestamp, close, rsi_14, macd_histogram, volume_ratio, bb_position, ema_stack, atr_14})
  (:MarketRegime {regime_id, type, start_date, end_date, nifty_return_pct, description})
  (:Condition {condition_id, timestamp, rsi_bucket, trend_direction, fii_flow_direction, crude_level, volatility_regime})

RELATIONSHIPS:
  (:Company)-[:BELONGS_TO_SECTOR]->(:Sector)
  (:Company)-[:LISTED_ON]->(:Index)
  (:Event)-[:AFFECTS {impact_score, lag_days}]->(:Company)
  (:Event)-[:AFFECTS_SECTOR {impact_score}]->(:Sector)
  (:Event)-[:RELATES_TO {relation}]->(:MacroIndicator)
  (:Event)-[:TRIGGERS {lag_days}]->(:Event)
  (:PriceSnapshot)-[:PRICE_OF]->(:Company)
  (:PriceSnapshot)-[:RECORDED_DURING]->(:MarketRegime)
  (:Event)-[:FOLLOWED_BY_PRICE {symbol, days_after, return_pct, max_drawdown_pct}]->(:PriceSnapshot)
  (:Condition)-[:OBSERVED_FOR]->(:Company)
  (:Condition)-[:DURING_REGIME]->(:MarketRegime)
  (:Condition)-[:LED_TO_OUTCOME {days_forward, return_pct, outcome}]->(:PriceSnapshot)
  (:Company)-[:CORRELATED_WITH {correlation, period_days, as_of}]->(:Company)
"""
