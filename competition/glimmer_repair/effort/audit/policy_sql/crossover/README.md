# Does the same analyst still work when the SQL interface changes?

We froze this exercise after training the six policy adapters, before inspecting any policy scores. It uses the same Glimmer weights, generation settings and worked-example format. There is no additional training. Each model sees each question separately in each interface. This removes the confound that arises when comparing different weights using different interfaces. The prompt, output length and work done by the helper still change together.

Four new pairs cover launch fees, wasted spend, a shared budget and payouts. Some operations resemble previous questions. The wording, combinations, layout and histories are new. We wrote them ourselves. The test shares the same sampling contract and assumes the source mapping is known.

Each model answers 64 prompts. A point requires both meanings in both phrasings on all 20 histories. Four pairs times two backup choices give eight points per interface. Also count individual prompts solved across all histories and unusable executions. SQLite reference queries must match a separate Python simulation. Each pair must agree somewhere and differ elsewhere.

Report the full matrix. For each set of three adapters, compare against base in the same interface. Count a transferable training gain only if the adapters beat base in at least two seeds and on average **in each interface**. A gain confined to the training format is narrower. Compare each model with itself across interfaces to measure sensitivity to the complete interface change. These repeated questions support descriptive comparisons only. Leave the original candidate fixed.

## Reproduce

Run from the project root. The first command scores the archived predictions on CPU. The second block incurs charges for one H200 and requires the private weights from the parent study in a Modal volume with an unused output directory. Supply CELL_VOLUME if using a different volume.

```bash
python -m competition.glimmer_repair.effort.audit.policy_sql.crossover.score competition/glimmer_repair/effort/audit/policy_sql/crossover/results > /tmp/swap.json
cmp /tmp/swap.json competition/glimmer_repair/effort/audit/policy_sql/crossover/results/report.json
```

```bash
export PYTHONPATH="$PWD" CELL_SOURCE=/tmp/swap.tar.gz
git archive --format=tar.gz HEAD competition/glimmer_repair jinja-templates/muse-glimmer > "$CELL_SOURCE"
modal run --detach competition/glimmer_repair/effort/audit/policy_sql/crossover/modal_run.py::compare
```

## Results

Every model scored zero complete pairs in both interfaces. Neither training method met the transfer rule. Individual answers reveal a difference the strict score hides. Original Glimmer solved zero full-SQL questions and 12 short ones. Full-SQL training raised the first count to 12, 10 and 10, but its short scores were 15, 11 and 8. Short-SQL training solved 10, 2 and 13 short questions. Giving those same weights full SQL produced only 2, 1 and 3 successes. These results give little reason to rely on the models for new pricing rules.

| Model | Full /8 | Short /8 | Full single /32 | Short single /32 | Full unusable /640 | Short unusable /640 |
|---|---:|---:|---:|---:|---:|---:|
| base | 0 | 0 | 0 | 12 | 101 | 0 |
| raw-41 | 0 | 0 | 12 | 15 | 0 | 20 |
| projection-41 | 0 | 0 | 2 | 10 | 321 | 0 |
| raw-42 | 0 | 0 | 10 | 11 | 81 | 40 |
| projection-42 | 0 | 0 | 1 | 2 | 182 | 80 |
| raw-43 | 0 | 0 | 10 | 8 | 20 | 40 |
| projection-43 | 0 | 0 | 3 | 13 | 200 | 40 |
