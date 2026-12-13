---
license: apache-2.0
language: [en]
configs:
  - config_name: prompts
    data_files:
      - split: test
        path: prompts.jsonl
---

# What Counts as Done? · Held-out coding workflow questions

Evaluation package for the White Circle Halo Competition. Keep this split out of training and model selection.

The 48 single-turn prompts form 24 pairs. Each pair changes one metric definition. The two database layouts and wording families are absent from the selected training set. The metric concepts recur. The logs describe fictional coding agents.

Feed only the messages in `prompts.jsonl` to the analyst, one conversation at a time. Keep the ID for scoring. The separate archive contains the same prompts, the contracts and reference SQL in `test.jsonl`, and the SQLite fixtures at their relative paths. Several questions share the same logs. Never supply the contracts or reference answers as hints.

A pair earns one point when both queries return the expected rows on every fixture. Row order is irrelevant here. Repeated rows count. Use the isolated executor in the competition repository. The generator independently checks reference answers against Python calculations. The evaluation tests SQL interpretation on these layouts. It cannot rank real agents or establish reliability across all schemas.
