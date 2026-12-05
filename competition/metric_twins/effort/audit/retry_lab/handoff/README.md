# Does retry training transfer to a different backup agent?

Freeze this diagnostic before viewing either study's predictions. Every model sees the same strong self-join hint, greedy decoding and token cap. Run all fifteen trained variants, base and the previously selected adapter. No new training, selection or prompting changes follow from these scores.

Earlier retry lessons pair two distinct attempts by the same agent. Here the backup must be the other agent. This changes the join, the number of possible draws and the interpretation of the result. Four meaning-changing pairs have two phrasings per question. A robust pair needs all four answers correct on four synthetic edge cases and the same 60 overlapping METR comparisons as the retry study. Only the questions are new. This is an analyst-authored transfer test on a known data source. It is too small to establish generality.

Report complete pairs, individual questions correct everywhere, and how often both phrasings work. For the first metric, lower cost is better. Count wrong starting-team rankings, tie changes and unusable answers on the 60 historical comparisons for both phrasings. Never count an unusable result as a win. Both teams are sampled independently. Their records reveal nothing about how a real handoff with shared context would perform.

## Replay

Use the pinned METR download from the [context study](../../../decisions/CONTEXT.md). The CPU scorer regenerates the histories and checks the reference SQL against enumeration. For fresh inference, set CELL_SOURCE and CELL_VOLUME as in the [retry study](../README.md) with all fifteen adapters in the volume. Use a fresh output directory. The Modal command incurs GPU charges.

```bash
d=competition/metric_twins/effort/audit/retry_lab/handoff
python -m competition.metric_twins.effort.audit.retry_lab.handoff.score "$d/results" /tmp/metr-runs.jsonl > /tmp/handoff.json
cmp /tmp/handoff.json "$d/results/report.json"
modal run --detach "$d/modal_run.py::compare"
```
