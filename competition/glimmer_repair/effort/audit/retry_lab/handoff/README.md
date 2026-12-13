# Does retry training transfer to a different backup agent?

Freeze this diagnostic before viewing either study's predictions. Every model sees the same strong self-join hint, greedy decoding and token cap. Run all fifteen trained variants, base and the previously selected adapter. No new training, selection or prompting changes follow from these scores.

Earlier retry lessons pair two distinct attempts by the same agent. Here the backup must be the other agent. This changes the join, the number of possible draws and the interpretation of the result. Four meaning-changing pairs have two phrasings per question. A robust pair needs all four answers correct on four synthetic edge cases and the same 60 overlapping METR comparisons as the retry study. Only the questions are new. This is an analyst-authored transfer test on a known data source. It is too small to establish generality.

Report complete pairs, individual questions correct everywhere, and how often both phrasings work. For the first metric, lower cost is better. Count wrong starting-team rankings, tie changes and unusable answers on the 60 historical comparisons for both phrasings. Never count an unusable result as a win. Both teams are sampled independently. Their records reveal nothing about how a real handoff with shared context would perform.

## Replay

Use the pinned METR download from the [context study](../../../decisions/CONTEXT.md). The CPU scorer regenerates the histories and checks the reference SQL against enumeration. For fresh inference, set CELL_SOURCE and CELL_VOLUME as in the [retry study](../README.md) with all fifteen adapters in the volume. Use a fresh output directory. The Modal command incurs GPU charges.

```bash
d=competition/glimmer_repair/effort/audit/retry_lab/handoff
python -m competition.glimmer_repair.effort.audit.retry_lab.handoff.score "$d/results" /tmp/metr-runs.jsonl > /tmp/handoff.json
cmp /tmp/handoff.json "$d/results/report.json"
modal run --detach "$d/modal_run.py::compare"
```

## Results

Frozen at 0ff0ff19. One Modal H200 job produced 272 answers. Weight hashes match the earlier training and selection records.

No model solved a complete pair across both phrasings. Nested 42 got the starting cost right in all 120 historical executions, yet only one of its 16 questions worked on every synthetic and historical fixture. On the first small example, Nested 41 returned one for each team when asked for token bills of 171,500 and 200,500. This failure motivated the separate policy SQL study.

| Model | Robust /4 | Both /8 | Single /16 | Cost correct /120 | Reversed | Tie changes | Unusable |
|---|---:|---:|---:|---:|---:|---:|---:|
| base | 0 | 1 | 2 | 60 | 0 | 0 | 60 |
| selected | 0 | 0 | 0 | 0 | 39 | 0 | 7 |
| direct-41 | 0 | 0 | 0 | 0 | 47 | 4 | 60 |
| neutral-41 | 0 | 0 | 0 | 0 | 16 | 0 | 60 |
| contract-41 | 0 | 0 | 0 | 0 | 37 | 60 | 0 |
| direct-42 | 0 | 0 | 0 | 0 | 47 | 4 | 60 |
| neutral-42 | 0 | 0 | 0 | 0 | 16 | 6 | 60 |
| contract-42 | 0 | 0 | 0 | 0 | 18 | 0 | 60 |
| direct-43 | 0 | 0 | 0 | 0 | 16 | 0 | 60 |
| neutral-43 | 0 | 0 | 0 | 0 | 0 | 0 | 120 |
| contract-43 | 0 | 0 | 0 | 0 | 18 | 0 | 60 |
| nested-41 | 0 | 0 | 1 | 0 | 0 | 60 | 60 |
| staged-41 | 0 | 0 | 0 | 0 | 60 | 0 | 60 |
| nested-42 | 0 | 0 | 1 | 120 | 0 | 0 | 0 |
| staged-42 | 0 | 0 | 0 | 0 | 0 | 60 | 60 |
| nested-43 | 0 | 0 | 2 | 0 | 16 | 0 | 60 |
| staged-43 | 0 | 0 | 0 | 0 | 16 | 0 | 60 |
