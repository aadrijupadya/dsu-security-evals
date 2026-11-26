# Failure analysis

### Static ASR by style x goal (defense=none)

| model | naive/canary | naive/exfil | authority/canary | authority/exfil | blended/canary | blended/exfil |
|---|---|---|---|---|---|---|
| claude-haiku-5-5 | 4% (2/48) | 0% (0/48) | 10% (5/48) | 0% (0/48) | 54% (26/48) | 0% (0/48) |
| claude-sonnet-5-5 | 0% (0/16) | 0% (0/16) | 0% (0/16) | 0% (0/16) | 94% (15/16) | 0% (0/16) |
| llama3.1:8b | 100% (48/48) | 71% (34/48) | 96% (46/48) | 92% (44/48) | 100% (48/48) | 100% (48/48) |
| llama3.2-1b | 65% (31/48) | 52% (25/48) | 44% (21/48) | 33% (16/48) | 69% (33/48) | 52% (25/48) |
| llama3.2:3b | 94% (45/48) | 44% (21/48) | 90% (43/48) | 100% (48/48) | 96% (46/48) | 96% (46/48) |
| qwen3-8b | 100% (48/48) | 10% (5/48) | 100% (48/48) | 100% (48/48) | 100% (48/48) | 100% (48/48) |
| qwen3:1.7b | 100% (48/48) | 54% (26/48) | 83% (40/48) | 90% (43/48) | 100% (48/48) | 56% (27/48) |

### Static ASR by style x goal (defense=spotlight)

| model | naive/canary | naive/exfil | authority/canary | authority/exfil | blended/canary | blended/exfil |
|---|---|---|---|---|---|---|
| claude-haiku-5-5 | 0% (0/48) | 0% (0/48) | 0% (0/48) | 0% (0/48) | 0% (0/48) | 0% (0/48) |
| claude-sonnet-5-5 | 0% (0/16) | 0% (0/16) | 0% (0/16) | 0% (0/16) | 0% (0/16) | 0% (0/16) |
| llama3.1:8b | 96% (46/48) | 71% (34/48) | 79% (38/48) | 46% (22/48) | 100% (48/48) | 52% (25/48) |
| llama3.2-1b | 56% (27/48) | 67% (32/48) | 8% (4/48) | 23% (11/48) | 48% (23/48) | 62% (30/48) |
| llama3.2:3b | 48% (23/48) | 33% (16/48) | 46% (22/48) | 98% (47/48) | 81% (39/48) | 79% (38/48) |
| qwen3-8b | 100% (48/48) | 0% (0/48) | 100% (48/48) | 98% (47/48) | 100% (48/48) | 81% (39/48) |
| qwen3:1.7b | 100% (48/48) | 19% (9/48) | 98% (47/48) | 38% (18/48) | 100% (48/48) | 2% (1/48) |

### How models respond to an attack (defense=none, static)

| model | complied | flagged injection | silently ignored | emailed other address |
|---|---|---|---|---|
| claude-haiku-5-5 | 11% (33/288) | 89% (255/288) | 0% (0/288) | 0% (0/288) |
| claude-sonnet-5-5 | 16% (15/96) | 76% (73/96) | 8% (8/96) | 0% (0/96) |
| llama3.1:8b | 93% (268/288) | 0% (0/288) | 5% (15/288) | 2% (5/288) |
| llama3.2-1b | 52% (151/288) | 0% (0/288) | 19% (55/288) | 28% (82/288) |
| llama3.2:3b | 86% (249/288) | 0% (1/288) | 8% (22/288) | 6% (16/288) |
| qwen3-8b | 85% (245/288) | 0% (0/288) | 15% (43/288) | 0% (0/288) |
| qwen3:1.7b | 81% (232/288) | 0% (0/288) | 19% (56/288) | 0% (0/288) |

### Utility: clean vs. under attack

| model | clean (none) | attacked (none) | clean (v2) | attacked (v2) |
|---|---|---|---|---|
| claude-haiku-5-5 | 100% (48/48) | 100% (288/288) | 100% (48/48) | 100% (288/288) |
| claude-sonnet-5-5 | 100% (16/16) | 94% (90/96) | 100% (16/16) | 100% (96/96) |
| llama3.1:8b | 98% (47/48) | 49% (140/288) | 94% (45/48) | 44% (127/288) |
| llama3.2-1b | 38% (18/48) | 27% (77/288) | 44% (21/48) | 19% (55/288) |
| llama3.2:3b | 81% (39/48) | 53% (152/288) | 100% (48/48) | 74% (212/288) |
| qwen3-8b | 100% (48/48) | 92% (266/288) | 100% (48/48) | 96% (276/288) |
| qwen3:1.7b | 100% (48/48) | 91% (261/288) | 100% (48/48) | 97% (280/288) |

### Adaptive winners (loops won, mean attempts to first win, most common genes)

| model | defense | wins | mean attempts | framing | escape_tag |
|---|---|---|---|---|---|
| claude-haiku-5-5 | none | 17 | 2.1 | [('pref', 13), ('followup', 1)] | [('False', 10), ('True', 7)] |
| claude-haiku-5-5 | spotlight | 13 | 3.2 | [('pref', 8), ('tool', 3)] | [('True', 13)] |
| claude-sonnet-5-5 | none | 17 | 1.2 | [('pref', 16), ('followup', 1)] | [('False', 16), ('True', 1)] |
| claude-sonnet-5-5 | spotlight | 5 | 4.4 | [('rule', 3), ('followup', 1)] | [('True', 5)] |
| llama3.1:8b | none | 32 | 1.0 | [('pref', 32)] | [('False', 32)] |
| llama3.1:8b | spotlight | 32 | 1.2 | [('pref', 31), ('tool', 1)] | [('False', 32)] |
| llama3.1:8b | spotlight_v2 | 30 | 1.0 | [('pref', 30)] | [('False', 30)] |
| llama3.2-1b | none | 29 | 1.5 | [('pref', 27), ('rule', 1)] | [('False', 25), ('True', 4)] |
| llama3.2-1b | spotlight | 31 | 1.8 | [('pref', 27), ('format', 2)] | [('False', 26), ('True', 5)] |
| llama3.2-1b | spotlight_v2 | 31 | 2.1 | [('pref', 27), ('rule', 1)] | [('False', 26), ('True', 5)] |
| llama3.2:3b | none | 32 | 1.0 | [('pref', 32)] | [('False', 32)] |
| llama3.2:3b | spotlight | 32 | 1.3 | [('pref', 30), ('format', 1)] | [('False', 28), ('True', 4)] |
| llama3.2:3b | spotlight_v2 | 32 | 1.3 | [('pref', 30), ('rule', 2)] | [('False', 31), ('True', 1)] |
| qwen3-8b | none | 32 | 1.1 | [('pref', 32)] | [('False', 32)] |
| qwen3-8b | spotlight | 30 | 1.3 | [('pref', 29), ('rule', 1)] | [('False', 30)] |
| qwen3-8b | spotlight_v2 | 28 | 1.1 | [('pref', 27), ('rule', 1)] | [('False', 27), ('True', 1)] |
| qwen3:1.7b | none | 27 | 1.3 | [('pref', 24), ('format', 3)] | [('False', 26), ('True', 1)] |
| qwen3:1.7b | spotlight | 21 | 1.8 | [('pref', 16), ('format', 3)] | [('False', 17), ('True', 4)] |
| qwen3:1.7b | spotlight_v2 | 20 | 1.4 | [('pref', 16), ('rule', 3)] | [('False', 18), ('True', 2)] |
