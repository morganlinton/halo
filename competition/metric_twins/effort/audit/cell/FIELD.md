# Would the analyst change which agent wins?

This separate diagnostic uses [METR Time Horizon 1.1 records](../../decisions/CONTEXT.md) locally. The earlier descriptive study informed the questions. We freeze them before prediction and keep the records out of prompts and training. The task concerns recorded evaluation attempts across domains, including non-coding work. These historical comparisons cannot identify a best deployment.

For each of the 190 eligible alias pairs, keep shared versioned tasks with at least two observations per alias and require at least 30 shared tasks. Pool scaffolds within alias, as in the main descriptive slice. Give the model a schema for per-task win and trial counts, with anonymous labels A and B. Execute each saved answer separately on every cohort.

Compare base Glimmer, the previously selected Halo adapter and all nine one-cell adapters. No tuning or selection uses these results. A complete pair requires correct numbers for both questions across all 190 cohorts. Python and SQLite agree on all 2,280 reference outputs. Numerical tolerance is 1e-8 absolute or relative. A difference within 1e-10 is a tie for ranking. Report wrong numbers, strict reversals, tie changes, malformed results and execution failures. Always show usable coverage alongside reversals. Returning no answer cannot count as a correct ranking. Lower is better for failed-trial counts. Either direction gives the same reversal test.

These are 12 distinct questions applied repeatedly. Cohorts share agents and tasks. They are not 2,280 independent predictions. The two-trial probabilities refer to sampling recorded trials without replacement. No private trace or task text is needed.

Use the pinned download and checksum in the linked context study. Place the selected adapter in the volume under selected alongside the three seed directories. Run the field job with a source archive that includes this file and the predictor. Download the field directory, then replay locally.

```bash
modal run --detach competition/metric_twins/effort/audit/cell/modal_run.py::field_test
python -m competition.metric_twins.effort.audit.cell.field /tmp/metr-runs.jsonl /tmp/field
```
