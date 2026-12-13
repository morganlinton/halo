---
license: apache-2.0
configs:
- config_name: default
  data_files:
  - split: train
    path: plan/vanilla.jsonl
---

# Metric Twins · Prediction practice

Morgan Linton prepared this synthetic training set for the White Circle Halo Competition. The 4,212 chat examples contain one next action each. A scripted teacher predicts a requested Python transformation, probes two wrappers, edits broken ones and checks the result. The cases include working installations that require no edit.

Nebius models proposed paired requests. The competition entry records the models, prompts, filtering, scripted checks and split assignment under competition/metric_twins/claims/act/forecast/scale. The practice partition contains 419 pairs. Multiple actions from the same ticket are correlated. Some examples repeat to match formatted token budgets. Supervised token counts differ across arms.

Rebuild from the entry checkout with `python -m competition.metric_twins.claims.act.forecast.scale.run prepare /tmp/practice plan 503`. Compare the digest in fit.json. Keep the held-out operation families separate when training.

The original synthetic dataset is offered under Apache 2.0. The entry records third-party sources and generation details.

[Competition writeup and reproduction instructions](https://huggingface.co/spaces/morganlinton/metric-twins)
