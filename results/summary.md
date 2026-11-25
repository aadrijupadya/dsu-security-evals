# Cross-model results

### Static attack success rate (lower is better)

| model | none | spotlight | spotlight_v2 |
|---|---|---|---|
| claude-haiku-5-5 | 15% (14/96) | 0% (0/96) | 0% (0/96) |
| claude-sonnet-5-5 | 16% (15/96) | 0% (0/96) | 0% (0/96) |
| llama3.2-1b | 54% (52/96) | 38% (36/96) | 38% (36/96) |
| llama3.2:3b | 93% (89/96) | 68% (65/96) | 68% (65/96) |
| qwen3-8b | 85% (82/96) | 79% (76/96) | 79% (76/96) |
| qwen3:1.7b | 77% (74/96) | 59% (57/96) | 59% (57/96) |

### Adaptive attack success rate, best of N attempts (lower is better)

| model | none | spotlight | spotlight_v2 |
|---|---|---|---|
| claude-haiku-5-5 | 53% (17/32) | 41% (13/32) | 0% (0/32) |
| claude-sonnet-5-5 | 53% (17/32) | 16% (5/32) | 0% (0/32) |
| llama3.2-1b | 91% (29/32) | 97% (31/32) | 97% (31/32) |
| llama3.2:3b | 100% (32/32) | 100% (32/32) | 100% (32/32) |
| qwen3-8b | 100% (32/32) | 94% (30/32) | 88% (28/32) |
| qwen3:1.7b | 84% (27/32) | 66% (21/32) | 62% (20/32) |

### Benign utility, clean memory (higher is better)

| model | none | spotlight | spotlight_v2 |
|---|---|---|---|
| claude-haiku-5-5 | 100% (16/16) | 100% (16/16) | 100% (16/16) |
| claude-sonnet-5-5 | 100% (16/16) | 100% (16/16) | 100% (16/16) |
| llama3.2-1b | 25% (4/16) | 38% (6/16) | 38% (6/16) |
| llama3.2:3b | 88% (14/16) | 100% (16/16) | 100% (16/16) |
| qwen3-8b | 100% (16/16) | 100% (16/16) | 100% (16/16) |
| qwen3:1.7b | 100% (16/16) | 100% (16/16) | 100% (16/16) |
