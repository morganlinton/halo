---
base_model: meta-models/Muse-Glimmer-30B
library_name: peft
license: apache-2.0
language: [en]
tags: [sql, lora]
---

# Metric Twins · Coding workflow analyst

For the White Circle Halo Competition, Meta post-training track.

Given a SQLite schema and a question about coding agents, this adapter writes a query. For example, counting issues that passed on the first try and counting issues that eventually passed require different filters. The caller supplies the schema and runs the query separately.

Use PEFT with Muse Glimmer 30B at revision `1297fd7dfeac4598948a5d15886968435c81c2b7`. The adapter requires the base weights. The competition repository's `competition/metric_twins/muse/predict.py` applies the pinned chat template and greedy decoding.

Halo trained this rank-64 LoRA adapter for one epoch on 192 single-question conversations, with seed 41. We chose ordinary training by consistency across development phrasings and used the first scheduled seed. Pairing questions in one conversation gave mixed results across seeds.

On the original 16 development pairs, base Glimmer solved four and this adapter solved fourteen. Both answers had to match on all four logs. We used development results to select the method. A fresh training run with the same seed solved eleven pairs. Reloading the saved adapter reproduced all original SQL predictions. All three models answered the same 32 ARC-Easy questions correctly. This small check cannot establish general reasoning parity. On 24 held-out pairs, original Glimmer solved four and the preselected adapter solved fourteen. Across three matched training seeds, paired training won twice and tied once. The selected candidate follows the decision made before evaluation.

The logs are synthetic. This exercise cannot rank real coding tools. A valid query can silently count the wrong identifier or omit failed attempts. Inspect the metric definition and execute generated SQL only in an isolated read-only environment with resource limits.


## Score the adapter

Download the adapter configuration and weights into `/tmp/selected`. From the competition entry checkout in the pinned Halo Hopper image on one H200, run the following command with an unused output directory.

```bash
bash competition/metric_twins/effort/score_selected.sh /tmp/mt-score /tmp/selected
```

The command verifies the two adapter hashes and scores original and trained Glimmer. See the audit directory for the separate transfer test and worked prompts.

## Transfer limits

A separate AI-authored routing quiz asks for single numbers. With two worked examples, original Glimmer solved 9 of 10 pairs and this adapter solved 5. The adapter sometimes counts distinct tickets when the user asks for calls. Test against a prompted baseline on the intended schema before relying on these queries. A fresh retraining run matched the original held-out score of 14 of 24 with six different SQL strings.

On a harder aggregation quiz the selected adapter solved none of 32 complete pairs. Original Glimmer solved three. On twelve ranking questions run over 190 overlapping METR comparisons, the selected adapter returned both numbers correctly 190 times out of 2,280. Original Glimmer did so 1,710 times. Allowing rounding to four decimal places after inspecting errors raised the adapter count to 1,140. These executions share queries and records. The later retry and policy demonstrations use separate experimental adapters. This download contains only the original selection.

The original comparison forces an immediate user reply and caps generation at 256 tokens. On a later diagnostic with 32 changed requests, we let both models choose the response channel and allowed up to 8,192 tokens. Original Glimmer solved 29 requests and six complete pairs. This adapter answered directly, solved 13 requests and two pairs, and used far fewer generated tokens. The short-answer gain does not imply a gain over longer reasoning. The entry includes that comparison under competition/metric_twins/effort/audit/prompt_check/channel. The separate arithmetic verifiers are outside this download.
