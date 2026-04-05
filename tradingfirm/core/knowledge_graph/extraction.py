"""LLM-based quad extraction from financial news.

Extracts (subject, relation, object, timestamp) quads and ingests them into Neo4j.
Uses the quick-thinking LLM (Haiku) for cheap, fast extraction.
"""

import json
import uuid
from datetime import datetime

from tradingfirm.core.knowledge_graph.entity_map import resolve_entity

EXTRACTION_PROMPT = """You are a financial knowledge graph extraction system. Given a financial news
item, extract structured facts as (subject, relation, object, timestamp) quads.

NEWS ITEM:
Headline: {headline}
Snippet: {snippet}
Published: {pub_date}

RULES:
1. Subjects and objects must be one of: Company (use stock ticker), Sector, Index, MacroIndicator.
2. Relations must be one of: AFFECTS, TRIGGERS, RELATES_TO, CAUSES, BENEFITS, HARMS,
   UPGRADES, DOWNGRADES, ACQUIRES, PARTNERS_WITH, COMPETES_WITH.
3. Include sentiment_score (-1.0 to +1.0) for each quad.
4. Include event_type from: earnings_beat, earnings_miss, rate_hike, rate_cut,
   policy_change, geopolitical, management_change, merger_acquisition,
   sector_rotation, fii_outflow, fii_inflow, upgrade, downgrade, buyback, split, other.
5. Include your confidence (0.0-1.0) in extraction accuracy.
6. If news is too vague for a meaningful quad, return empty array [].
7. Extract 1-3 quads max per news item.

OUTPUT FORMAT (JSON array only, no other text):
[
  {{
    "subject": {{"name": "RBI", "type": "MacroIndicator"}},
    "relation": "TRIGGERS",
    "object": {{"name": "Banking", "type": "Sector"}},
    "timestamp": "{pub_date}",
    "event_type": "rate_cut",
    "sentiment_score": 0.6,
    "confidence": 0.85,
    "description": "RBI 25bps cut expected to boost banking sector lending margins"
  }}
]"""

CONFIDENCE_THRESHOLD = 0.6


class GraphExtractor:
    """Extracts knowledge graph quads from financial news using LLM."""

    def __init__(self, llm, neo4j_driver):
        self.llm = llm
        self.driver = neo4j_driver

    def extract_quads(self, news_items: list[dict]) -> list[dict]:
        """Batch-extract quads from a list of news items.

        Args:
            news_items: List of dicts with keys: headline, snippet, pub_date

        Returns:
            List of validated quad dicts ready for ingestion.
        """
        all_quads = []

        for item in news_items:
            prompt = EXTRACTION_PROMPT.format(
                headline=item.get("headline", ""),
                snippet=item.get("snippet", "")[:500],
                pub_date=item.get("pub_date", datetime.now().strftime("%Y-%m-%d")),
            )

            try:
                response = self.llm.invoke(prompt)
                content = response.content.strip()

                # Strip markdown fences if present
                if content.startswith("```"):
                    content = content.split("\n", 1)[-1].rsplit("```", 1)[0]

                quads = json.loads(content)

                for quad in quads:
                    if quad.get("confidence", 0) >= CONFIDENCE_THRESHOLD:
                        quad = self._resolve_entities(quad)
                        quad["event_id"] = str(uuid.uuid4())
                        quad["source"] = item.get("source", "unknown")
                        all_quads.append(quad)

            except (json.JSONDecodeError, Exception):
                # Skip items where extraction fails
                continue

        return all_quads

    def _resolve_entities(self, quad: dict) -> dict:
        """Resolve raw entity names to canonical graph node identifiers."""
        for field in ("subject", "object"):
            entity = quad.get(field, {})
            raw_name = entity.get("name", "")
            resolved = resolve_entity(raw_name)
            if resolved:
                entity["type"], entity["canonical"] = resolved
            else:
                entity["canonical"] = raw_name
        return quad

    def ingest_quads(self, quads: list[dict]):
        """Write extracted quads into Neo4j using MERGE for idempotency."""
        with self.driver.session() as session:
            for quad in quads:
                self._ingest_single_quad(session, quad)

    def _ingest_single_quad(self, session, quad: dict):
        """Ingest a single quad into Neo4j."""
        subject = quad.get("subject", {})
        obj = quad.get("object", {})
        relation = quad.get("relation", "AFFECTS")

        # Create the Event node
        session.run(
            """
            MERGE (e:Event {event_id: $event_id})
            ON CREATE SET
                e.type = $event_type,
                e.headline = $headline,
                e.description = $description,
                e.timestamp = datetime($timestamp),
                e.source = $source,
                e.confidence = $confidence,
                e.sentiment_score = $sentiment_score
            """,
            event_id=quad["event_id"],
            event_type=quad.get("event_type", "other"),
            headline=quad.get("description", "")[:200],
            description=quad.get("description", ""),
            timestamp=quad.get("timestamp", datetime.now().isoformat()),
            source=quad.get("source", "unknown"),
            confidence=quad.get("confidence", 0.5),
            sentiment_score=quad.get("sentiment_score", 0.0),
        )

        # Create/merge subject node and link to event
        self._merge_entity_node(session, subject)
        self._merge_entity_node(session, obj)

        # Create relationship: Event → Object (the entity being affected)
        obj_canonical = obj.get("canonical", obj.get("name", ""))
        obj_type = obj.get("type", "Company")

        if obj_type == "Company":
            session.run(
                """
                MATCH (e:Event {event_id: $event_id})
                MATCH (c:Company {symbol: $symbol})
                MERGE (e)-[:AFFECTS {impact_score: $sentiment, relation: $relation}]->(c)
                """,
                event_id=quad["event_id"],
                symbol=obj_canonical,
                sentiment=quad.get("sentiment_score", 0.0),
                relation=relation,
            )
        elif obj_type == "Sector":
            session.run(
                """
                MATCH (e:Event {event_id: $event_id})
                MATCH (s:Sector {name: $name})
                MERGE (e)-[:AFFECTS_SECTOR {impact_score: $sentiment}]->(s)
                """,
                event_id=quad["event_id"],
                name=obj_canonical,
                sentiment=quad.get("sentiment_score", 0.0),
            )
        elif obj_type == "MacroIndicator":
            session.run(
                """
                MATCH (e:Event {event_id: $event_id})
                MATCH (m:MacroIndicator {name: $name})
                MERGE (e)-[:RELATES_TO {relation: $relation}]->(m)
                """,
                event_id=quad["event_id"],
                name=obj_canonical,
                relation=relation,
            )

    def _merge_entity_node(self, session, entity: dict):
        """Create or merge an entity node based on its type."""
        canonical = entity.get("canonical", entity.get("name", ""))
        entity_type = entity.get("type", "Company")

        if entity_type == "Company":
            session.run(
                "MERGE (c:Company {symbol: $symbol}) ON CREATE SET c.name = $name",
                symbol=canonical,
                name=entity.get("name", canonical),
            )
        elif entity_type == "Sector":
            session.run(
                "MERGE (s:Sector {name: $name})",
                name=canonical,
            )
        elif entity_type == "MacroIndicator":
            session.run(
                "MERGE (m:MacroIndicator {name: $name})",
                name=canonical,
            )
        elif entity_type == "Index":
            session.run(
                "MERGE (i:Index {symbol: $symbol}) ON CREATE SET i.name = $name",
                symbol=canonical,
                name=entity.get("name", canonical),
            )
