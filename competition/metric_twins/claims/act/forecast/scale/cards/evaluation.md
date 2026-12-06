---
license: apache-2.0
configs:
- config_name: default
  data_files:
  - split: validation
    path: dev.json
  - split: test
    path: final.json
---

# Metric Twins · Paired Python repairs

Morgan Linton prepared these synthetic evaluation tickets for the White Circle Halo Competition. The development split contains 48 request pairs. The test split contains 179 pairs from five held-out operation families. The evaluator expands each pair to two requests and four installations. A whole pair requires all eight finishes. The competition entry supplies the simulator, independent equivalence checker, model scores, proposal sources and reproduction commands. Use the test split only after fixing the training procedure.

The original synthetic dataset is offered under Apache 2.0. The entry records third-party sources and generation details.

[Competition writeup and reproduction instructions](https://huggingface.co/spaces/morganlinton/metric-twins)
