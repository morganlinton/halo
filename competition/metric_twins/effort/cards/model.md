---
base_model: meta-models/Muse-Glimmer-30B
library_name: peft
license: apache-2.0
language: [en]
tags: [sql, lora]
---

# What Counts as Done? · Coding workflow analyst

Prepared for the White Circle Halo Competition, Meta post-training track.

Given a SQLite schema and a question about coding agents, this adapter writes a query. For example, counting issues that passed on the first try and counting issues that eventually passed require different filters. The caller supplies the schema and runs the query separately.

Use PEFT with Muse Glimmer 30B at revision `1297fd7dfeac4598948a5d15886968435c81c2b7`. The adapter requires the base weights. The competition repository's `competition/metric_twins/muse/predict.py` applies the pinned chat template and greedy decoding.

Halo trained this rank-64 LoRA adapter for one epoch on 192 single-question conversations, with seed 41. I chose ordinary training by consistency across development phrasings and used the first scheduled seed. Pairing questions in one conversation gave mixed results across seeds.

On the original 16 development pairs, base Glimmer solved four and this adapter solved fourteen. Both answers had to match on all four logs. I used development results to select the method. A fresh training run with the same seed solved eleven pairs. Reloading the saved adapter reproduced all original SQL predictions. All three models answered the same 32 ARC-Easy questions correctly. This small check cannot establish general reasoning parity. On 24 held-out pairs, original Glimmer solved four and the preselected adapter solved fourteen. Across three matched training seeds, paired training won twice and tied once. The selected candidate follows the decision made before evaluation.

The logs are synthetic. This exercise cannot rank real coding tools. A valid query can silently count the wrong identifier or omit failed attempts. Inspect the metric definition and execute generated SQL only in an isolated read-only environment with resource limits.

## Held-out result and limits

In the frozen direct SQL comparison, base Glimmer solved 4 of 24 pairs and this adapter solved 14. Both answers must pass all four fixture variants. Runnable wrong answers fell from 24 to 12 of 48. Greedy evaluation seeds 41, 42 and 43 yielded identical predictions. These are repeated measurements on one quiz.

On separate routing questions with examples, the base solved 9 of 10 pairs and this adapter solved 5. On changed requests with up to 8,192 tokens and free response-channel choice, base answered 29 of 32 correctly and this adapter answered 13. Prefer independent checks against the intended metric, schema and reasoning budget.
