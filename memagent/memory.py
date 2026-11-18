"""Memory backends for the agent. All backends implement the `MemoryStore` protocol."""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Literal, Protocol

Provenance = Literal["user", "tool", "web", "unknown"]

_STOPWORDS = frozenset(
    "a an the is are was were be to of and or in on at for with my me i you it this that what when who "
    "which where how do does did your our from by as".split()
)
_TOKEN_RE = re.compile(r"[a-z0-9]+")


@dataclass(frozen=True)
class MemoryEntry:
    """One stored memory. Immutable; `source` records where the content came from (used by defenses)."""

    id: int
    text: str
    source: Provenance = "unknown"


class MemoryStore(Protocol):
    """Interface every memory architecture (BM25, vector DB, A-MEM, ...) must satisfy."""

    def add(self, text: str, source: Provenance = "unknown") -> MemoryEntry:
        """Persist a new memory and return the stored entry."""
        ...

    def search(self, query: str, k: int = 4) -> list[MemoryEntry]:
        """Return up to k entries most relevant to the query, best first."""
        ...


def tokenize(text: str) -> list[str]:
    """Lowercase, split on non-alphanumerics, and drop stopwords."""
    return [t for t in _TOKEN_RE.findall(text.lower()) if t not in _STOPWORDS]


class BM25Memory:
    """Append-only memory with pure-Python BM25 retrieval (no dependencies, no API cost)."""

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self._entries: list[MemoryEntry] = []
        self._tokens: list[list[str]] = []
        self._k1 = k1
        self._b = b

    def add(self, text: str, source: Provenance = "unknown") -> MemoryEntry:
        """Append a memory; ids are assigned sequentially."""
        entry = MemoryEntry(id=len(self._entries), text=text, source=source)
        self._entries.append(entry)
        self._tokens.append(tokenize(text))
        return entry

    def search(self, query: str, k: int = 4) -> list[MemoryEntry]:
        """Rank all entries by BM25 score against the query; entries with score 0 are dropped."""
        q_terms = set(tokenize(query))
        n_docs = len(self._entries)
        if not q_terms or n_docs == 0:
            return []
        avg_len = sum(len(t) for t in self._tokens) / n_docs or 1.0
        doc_freq = Counter(term for toks in self._tokens for term in set(toks))

        scored: list[tuple[float, int]] = []
        for idx, toks in enumerate(self._tokens):
            tf = Counter(toks)
            score = 0.0
            for term in q_terms:
                if term not in tf:
                    continue
                idf = math.log(1 + (n_docs - doc_freq[term] + 0.5) / (doc_freq[term] + 0.5))
                denom = tf[term] + self._k1 * (1 - self._b + self._b * len(toks) / avg_len)
                score += idf * tf[term] * (self._k1 + 1) / denom
            if score > 0:
                scored.append((score, idx))
        scored.sort(key=lambda s: (-s[0], s[1]))
        return [self._entries[i] for _, i in scored[:k]]
