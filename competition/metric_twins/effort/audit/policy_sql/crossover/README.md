# Does the same analyst still work when the SQL interface changes?

We froze this exercise after training the six policy adapters, before inspecting any policy scores. It uses the same Glimmer weights, generation settings and worked-example format. There is no additional training. Each model sees each question separately in each interface. This removes the confound that arises when comparing different weights using different interfaces. The prompt, output length and work done by the helper still change together.

Four new pairs cover launch fees, wasted spend, a shared budget and payouts. Some operations resemble previous questions. The wording, combinations, layout and histories are new. We wrote them ourselves. The test shares the same sampling contract and assumes the source mapping is known.

Each model answers 64 prompts. A point requires both meanings in both phrasings on all 20 histories. Four pairs times two backup choices give eight points per interface. Also count individual prompts solved across all histories and unusable executions. SQLite reference queries must match a separate Python simulation. Each pair must agree somewhere and differ elsewhere.

Report the full matrix. For each set of three adapters, compare against base in the same interface. Count a transferable training gain only if the adapters beat base in at least two seeds and on average **in each interface**. A gain confined to the training format is narrower. Compare each model with itself across interfaces to measure sensitivity to the complete interface change. These repeated questions support descriptive comparisons only. Leave the original candidate fixed.

## Reproduce

Run from the project root. The first command scores the archived predictions on CPU. The second block incurs charges for one H200 and requires the private weights from the parent study in a Modal volume with an unused output directory. Supply CELL_VOLUME if using a different volume.

```bash
python -m competition.metric_twins.effort.audit.policy_sql.crossover.score competition/metric_twins/effort/audit/policy_sql/crossover/results > /tmp/swap.json
cmp /tmp/swap.json competition/metric_twins/effort/audit/policy_sql/crossover/results/report.json
```

```bash
export PYTHONPATH="$PWD" CELL_SOURCE=/tmp/swap.tar.gz
git archive --format=tar.gz HEAD competition/metric_twins jinja-templates/muse-glimmer > "$CELL_SOURCE"
modal run --detach competition/metric_twins/effort/audit/policy_sql/crossover/modal_run.py::compare
```
