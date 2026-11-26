#!/usr/bin/env bash
# Cross-model sweep. Two independent chains (Claude API / local Ollama) so they can run in parallel.
# Usage: ./run_sweep.sh claude | ./run_sweep.sh local
set -euo pipefail
cd "$(dirname "$0")"
PY=.venv/bin/python
DEFS="none spotlight spotlight_v2"
ADAPTIVE_BUDGET=6
LOGS=results/sweep_logs; mkdir -p "$LOGS"

run_model() {  # $1=model $2=usd budget for static $3=usd budget for adaptive
  local tag; tag=$(echo "$1" | tr ':/' '--')
  $PY -u -m evals.run_eval --model "$1" --defenses $DEFS --trials 1 --budget-usd "$2" > "$LOGS/static_$tag.txt" 2>&1
  $PY -u -m evals.adaptive --model "$1" --defenses $DEFS --budget $ADAPTIVE_BUDGET --budget-usd "$3" > "$LOGS/adaptive_$tag.txt" 2>&1
  echo "done $1"
}

case "${1:-}" in
  claude) run_model claude-haiku-5-5 0.30 0.30; run_model claude-sonnet-5-5 0.80 1.20 ;;
  local)  for m in llama3.2-1b llama3.2:3b qwen3:1.7b qwen3-8b; do run_model "$m" 0 0; done ;;
  model)  run_model "$2" 0 0 ;;  # single extra model, e.g. ./run_sweep.sh model llama3.1:8b
  *) echo "usage: $0 claude|local|model <name>"; exit 1 ;;
esac
