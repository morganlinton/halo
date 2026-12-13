# Would the analyst change which agent wins?

This separate diagnostic uses [METR Time Horizon 1.1 records](../../decisions/CONTEXT.md) locally. The earlier descriptive study informed the questions. We freeze them before prediction and keep the records out of prompts and training. The task concerns recorded evaluation attempts across domains, including non-coding work. These historical comparisons cannot identify a best deployment.

For each of the 190 eligible alias pairs, keep shared versioned tasks with at least two observations per alias and require at least 30 shared tasks. Pool scaffolds within alias, as in the main descriptive slice. Give the model a schema for per-task win and trial counts, with anonymous labels A and B. Execute each saved answer separately on every cohort.

Compare base Glimmer, the previously selected Halo adapter and all nine one-cell adapters. No tuning or selection uses these results. A complete pair requires correct numbers for both questions across all 190 cohorts. Python and SQLite agree on all 2,280 reference outputs. Numerical tolerance is 1e-8 absolute or relative. A difference within 1e-10 is a tie for ranking. Report wrong numbers, strict reversals, tie changes, malformed results and execution failures. Always show usable coverage alongside reversals. Returning no answer cannot count as a correct ranking. Lower is better for failed-trial counts. Either direction gives the same reversal test.

These are 12 distinct questions applied repeatedly. Cohorts share agents and tasks. They are not 2,280 independent predictions. The two-trial probabilities refer to sampling recorded trials without replacement. No private trace or task text is needed.

Use the pinned download and checksum in the linked context study. Place the selected adapter in the volume under selected alongside the three seed directories. Run the field job with a source archive that includes this file and the predictor. Download the field directory, then replay locally.

```bash
modal run --detach competition/glimmer_repair/effort/audit/cell/modal_run.py::field_test
python -m competition.glimmer_repair.effort.audit.cell.field /tmp/metr-runs.jsonl /tmp/field
```

## Audit results

We froze the predictor at 0eabcbe0. Correct, wrong and unusable sum to 2,280 per row. Reversals and changes to ties are separate descriptions of usable answers. Each model supplied just 12 queries.

| Model | Pairs /6 | Correct | Wrong numbers | Unusable | Reversals | Tie changes |
|---|---:|---:|---:|---:|---:|---:|
| base | 3 | 1710 | 570 | 0 | 295 | 15 |
| selected | 0 | 190 | 1330 | 760 | 44 | 0 |
| agree-41 | 2 | 1140 | 950 | 190 | 67 | 366 |
| agree-42 | 2 | 760 | 950 | 570 | 254 | 1 |
| agree-43 | 1 | 380 | 1140 | 760 | 33 | 583 |
| expose-41 | 0 | 950 | 950 | 380 | 27 | 553 |
| expose-42 | 2 | 950 | 380 | 950 | 80 | 0 |
| expose-43 | 0 | 570 | 1520 | 190 | 19 | 197 |
| plain-41 | 2 | 1140 | 950 | 190 | 111 | 569 |
| plain-42 | 1 | 760 | 1330 | 190 | 61 | 355 |
| plain-43 | 1 | 570 | 1330 | 380 | 61 | 506 |

In comparison 7, I asked for the chance of at least one success in two different recorded trials, averaged equally across tasks. Original Glimmer put B ahead, 22.0% to 15.5%. After a first failure its formula forgot to subtract that failure from the remaining failures. The reference puts A ahead, 39.8% to 36.9%.

Original Glimmer returned both numbers correctly in 1,710 of 2,280 executions. The selected adapter managed 190, with 760 unusable outputs. Its lower reversal count is misleading. It also rounded despite explicit instructions. In a separate check after seeing the results, I allowed half a unit at the fourth decimal place. Its count rose to 1,140. Original Glimmer stayed at 1,710. None of the nine new adapters matched the base under either rule. The original training gain did not carry over to this task.

Replay after the pinned download above. The HTML shows every model query beside its reference and gives the first example of each observed failure type.

```bash
d=competition/glimmer_repair/effort/audit/cell/results
m=competition.glimmer_repair.effort.audit.cell
python -m "$m.field" /tmp/metr-runs.jsonl "$d/field" > /tmp/field.json
cmp /tmp/field.json "$d/field.json"
python -m "$m.field_show" /tmp/field.json "$d/field" /tmp/rankings.html
```

The [precision check](results/precision.json) accepts absolute errors up to 0.000050000001 on both values, including a small floating-point allowance. The original ranking and scoring rules remain unchanged. This check measures sensitivity to tolerance. It cannot establish that every newly accepted answer was correct before rounding.

```bash
python -m "$m.precision" /tmp/metr-runs.jsonl "$d/field" > /tmp/precision.json
cmp /tmp/precision.json "$d/precision.json"
```
