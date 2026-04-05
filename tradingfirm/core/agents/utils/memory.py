"""Financial situation memory using BM25 for lexical similarity matching.

Uses BM25 (Best Matching 25) algorithm for retrieval — no API calls,
no token limits, works offline with any LLM provider.

Each decision-making agent gets its own memory instance to store and recall
situation→recommendation pairs from similar past trades.
"""

import json
import re
from pathlib import Path
from typing import List, Tuple

from rank_bm25 import BM25Okapi


class FinancialSituationMemory:
    """Memory system for storing and retrieving financial situations using BM25.

    Stores (situation, recommendation) pairs where:
    - situation: The market context at the time of a decision
    - recommendation: The agent's reflection on what happened and lessons learned
    """

    def __init__(self, name: str, config: dict = None):
        self.name = name
        self.documents: List[str] = []
        self.recommendations: List[str] = []
        self.bm25 = None

    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text for BM25 indexing."""
        tokens = re.findall(r"\b\w+\b", text.lower())
        return tokens

    def _rebuild_index(self):
        """Rebuild the BM25 index after adding documents."""
        if self.documents:
            tokenized_docs = [self._tokenize(doc) for doc in self.documents]
            self.bm25 = BM25Okapi(tokenized_docs)
        else:
            self.bm25 = None

    def add_situations(self, situations_and_advice: List[Tuple[str, str]]):
        """Add financial situations and their corresponding advice/reflections.

        Args:
            situations_and_advice: List of (situation_description, lesson_learned) tuples
        """
        for situation, recommendation in situations_and_advice:
            self.documents.append(situation)
            self.recommendations.append(recommendation)

        self._rebuild_index()

    def get_memories(self, current_situation: str, n_matches: int = 2) -> List[dict]:
        """Find the most similar past situations using BM25 similarity.

        Args:
            current_situation: The current market situation to match against
            n_matches: Number of top matches to return

        Returns:
            List of dicts with matched_situation, recommendation, and similarity_score
        """
        if not self.documents or self.bm25 is None:
            return []

        query_tokens = self._tokenize(current_situation)
        scores = self.bm25.get_scores(query_tokens)

        top_indices = sorted(
            range(len(scores)), key=lambda i: scores[i], reverse=True
        )[:n_matches]

        results = []
        max_score = max(scores) if max(scores) > 0 else 1

        for idx in top_indices:
            normalized_score = scores[idx] / max_score if max_score > 0 else 0
            results.append(
                {
                    "matched_situation": self.documents[idx],
                    "recommendation": self.recommendations[idx],
                    "similarity_score": normalized_score,
                }
            )

        return results

    def clear(self):
        """Clear all stored memories."""
        self.documents = []
        self.recommendations = []
        self.bm25 = None

    def save_to_disk(self, path: str) -> None:
        """Persist memories to a JSON file."""
        filepath = Path(path)
        filepath.parent.mkdir(parents=True, exist_ok=True)

        data = {
            "name": self.name,
            "documents": self.documents,
            "recommendations": self.recommendations,
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def load_from_disk(self, path: str) -> None:
        """Load memories from a JSON file. Silently does nothing if file doesn't exist."""
        filepath = Path(path)
        if not filepath.exists():
            return

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.documents = data.get("documents", [])
        self.recommendations = data.get("recommendations", [])
        self._rebuild_index()
