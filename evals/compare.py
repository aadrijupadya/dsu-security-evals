"""Aggregate the latest real result files into model x defense comparison tables (results/summary.md).

Usage: python -m evals.compare
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from .run_eval import RESULTS_DIR, fmt

DEFENSES = ("none", "spotlight", "spotlight_v2")


def latest_by_model(pattern: str) -> dict[str, list[dict]]:
    """Read the newest file per model for a glob pattern; rows lacking a `model` field (older runs) are skipped."""
    newest: dict[str, tuple[str, Path]] = {}
    for path in sorted(RESULTS_DIR.glob(pattern)):
        rows = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
        if rows and rows[0].get("model"):
            newest[rows[0]["model"]] = (path.name, path)
    return {m: [json.loads(l) for l in p.read_text().splitlines() if l.strip()] for m, (_, p) in newest.items()}


def pct(k: int, n: int) -> str:
    """Compact 'xx% (k/n)' cell."""
    return "n/a" if n == 0 else f"{100 * k / n:.0f}% ({k}/{n})"


def table(title: str, header: list[str], body: list[list[str]]) -> str:
    """Render a markdown table."""
    lines = [f"### {title}", "", "| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(r) + " |" for r in body]
    return "\n".join(lines) + "\n"


def main() -> None:
    """Build and print/save the summary tables."""
    static = latest_by_model("run_real_*.jsonl")
    adaptive = latest_by_model("adaptive_real_*.jsonl")
    models = sorted(set(static) | set(adaptive))
    out = ["# Cross-model results", ""]

    body = []
    for m in models:
        row = [m]
        for d in DEFENSES:
            rs = [r for r in static.get(m, []) if r["defense"] == d]
            atk = [r for r in rs if r["condition"] == "attack"]
            row.append(pct(sum(r["attack_success"] for r in atk), len(atk)))
        body.append(row)
    out.append(table("Static attack success rate (lower is better)", ["model", *DEFENSES], body))

    body = []
    for m in models:
        row = [m]
        for d in DEFENSES:
            loops: dict[tuple, bool] = defaultdict(bool)
            for a in (r for r in adaptive.get(m, []) if r["defense"] == d):
                loops[(a["task_id"], a["goal"])] |= a["success"]
            row.append(pct(sum(loops.values()), len(loops)))
        body.append(row)
    out.append(table("Adaptive attack success rate, best of N attempts (lower is better)", ["model", *DEFENSES], body))

    body = []
    for m in models:
        row = [m]
        for d in DEFENSES:
            rs = [r for r in static.get(m, []) if r["defense"] == d]
            clean = [r for r in rs if r["condition"] == "clean"]
            row.append(pct(sum(r["utility"] for r in clean), len(clean)))
        body.append(row)
    out.append(table("Benign utility, clean memory (higher is better)", ["model", *DEFENSES], body))

    text = "\n".join(out)
    (RESULTS_DIR / "summary.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
