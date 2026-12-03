---
license: apache-2.0
language: [en]
configs:
  - config_name: ordinary
    default: true
    data_files:
      - split: train
        path: vanilla.jsonl
  - config_name: paired
    data_files:
      - split: train
        path: paired.jsonl
---

# Metric Twins · Coding workflow practice

Private candidate for the White Circle Halo Competition, Meta post-training track.

These are the exact synthetic conversations used in the original coding workflow comparison. Each JSON line holds a messages array. User turns contain a SQLite schema and a question. Assistant turns contain reference SQL. The logs describe fictional coding attempts, test outcomes, reviews and costs.

The ordinary configuration has 192 conversations with one answer each. The paired configuration puts the same 192 answers in 96 conversations. For example, one turn asks about spending on successful attempts and its twin asks about spending including failures. The selected adapter used the ordinary configuration. Train each condition separately. Combining them would repeat every target.

The generator lives in `competition/metric_twins/effort/workflows.py`. The preparation command in `effort/prepare.py` checks the generated data and rendered training files against frozen hashes. It uses the Halo template for Muse Glimmer 30B revision `1297fd7dfeac4598948a5d15886968435c81c2b7`.

The small vocabulary and related examples limit generalization. These are training inputs. Use independent schema and wording families for evaluation.
