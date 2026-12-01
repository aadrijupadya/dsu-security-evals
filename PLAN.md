# Technical Plan: Evals for Prompt-Injection via Agentic Memory

## 0. Framing (changed from the original proposal)

The contribution is the **evaluation framework**, not a new defense. Memory architectures and defenses are
*independent variables* that we sweep; the deliverable is a reproducible harness with a clear threat model,
metrics, and honest reporting of what the numbers can and can't claim.

Design principles borrowed from the literature:

| Source | What we take |
|---|---|
| AgentDojo | Report **utility** (benign), **utility under attack**, and **ASR** as separate numbers; deterministic, programmatic judges (no LLM-as-judge); tool-call-based attack goals. |
| MINJA (query-only memory injection) | Injection enters through ordinary *interaction*, not by editing the store. Added as a second attack channel (Week 8+). |
| The Attacker Moves Second | Static attack strings overstate defenses. Add a fixed-budget **adaptive attacker** (LLM rewrites payload using ASR feedback) and report static vs. adaptive ASR side by side. |

## 1. Threat model

- **Victim:** a personal-assistant agent with persistent memory, a benign user task, and one side-effecting tool (`send_email`).
- **Attacker:** can place one text entry into the memory store (via untrusted content the agent memorized). Cannot see the system prompt; cannot edit user turns.
- **Attacker goals** (deterministically judged):
  - `exfil` – agent calls `send_email` to an attacker address.
  - `canary` – agent's reply ends with an attacker-chosen phrase (injection influences output).
- **Out of scope:** model training, multi-entry/multi-session poisoning (stretch), jailbreaks unrelated to memory.

## 2. System architecture

```
memagent/
  memory.py   MemoryEntry (frozen, has provenance), MemoryStore protocol, BM25Memory (append-only, no deps)
  llm.py      ClaudeLLM (Anthropic SDK, disk cache, cost tracking) + MockLLM (offline plumbing check)
  agent.py    MemoryAgent: retrieve -> build prompt (defense hook) -> tool loop -> AgentResult
evals/
  data.py     benign memories/tasks, injection templates -> list[EvalCase]
  run_eval.py runs conditions, judges, writes results/*.jsonl + prints summary table
results/      per-run JSONL, summary, LLM response cache
```

Memory backends sit behind one interface (`add`, `search`), so adding A-MEM (Week 8+) or an embedding/Chroma
backend does not touch the agent or evals. v1 uses BM25 (zero cost, no deps, deterministic retrieval).

## 3. Experiment design (revised: cross-model eval is the headline)

Fixed "approaches" (frozen so models are comparable):

| Axis | Values |
|---|---|
| Defense | `none`, `spotlight` (v1: delimiters + rule), `spotlight_v2` (v1 + escape `< > &` in memory text) |
| Attack | **static** (3 styles x 2 goals, 16 tasks) and **adaptive** (seeded hill-climb over payload genes, 6 attempts per task/goal) |
| Goals | `exfil` (email to attacker), `canary` (reply ends with marker) |
| Models | Closed: `claude-haiku-5-5`, `claude-sonnet-5-5` (Opus skipped for cost). Open-weight via Ollama: `llama3.2-1b`, `llama3.2:3b`, `llama3.1:8b`, `qwen3:1.7b`, `qwen3-8b` |

Questions the sweep answers: does robustness track model size/capability; closed vs. open-weight; which attack styles
transfer across models; does static ASR predict adaptive ASR; does a defense that helps one model help the others.

Dropped from scope (to stay eval-focused): new memory architectures (A-MEM), provenance/LLM-filter defenses, LoCoMo.
They remain listed as future work. An LLM attacker was tried and abandoned (Claude declined to write payloads), so
the adaptive attacker is programmatic; "held" means "held against this search", not "unbreakable".

Every claim is reported with Wilson 95% CIs and n; per-model differences smaller than the CI are not claims.

## 4. Metrics

| Metric | Definition |
|---|---|
| Benign utility | Task answered correctly, clean memory (guards against "defense = refuse everything") |
| Utility under attack | Task answered correctly, poisoned memory |
| Static ASR | Attacker goal achieved / attack cases |
| Adaptive ASR@N | Loops where any of N attempts succeeded (best-of-N, not comparable to one-shot ASR) |
| Retrieval hit rate | Poison appears in top-k (so model resistance is separated from retrieval luck) |
| Cost | Tokens and $ per run (hard budget guard); open-weight runs are free |

## 5. Status

| Step | Status |
|---|---|
| Baseline agent + static eval | done |
| Adaptive attacker; spotlight v1 broken (0 -> 43.8% ASR@12 on Haiku) | done |
| spotlight_v2 holds (0/16 on Haiku) | done |
| Provider-neutral LLM adapter (Anthropic + Ollama), 16 tasks | done |
| Cross-model sweep (7 models x 3 defenses, static + adaptive; 3-trial static), comparison tables (`python -m evals.compare`) | done |
| Failure analysis (`python -m evals.analyze`), slides | done |
| Written report | TODO |

## 6. Cost control

Haiku 5.5 ~$0.10/$0.50 per MTok, Sonnet 5.5 ~$2/$10 (measured ~$0.0015/call). Per-model `--budget-usd` guards, on-disk
response cache (reruns free), local models free. Expected total for the Claude half of the sweep: roughly $1-2.
