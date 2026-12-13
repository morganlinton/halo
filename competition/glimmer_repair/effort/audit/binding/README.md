# Can Glimmer ignore a convincing stale column?

The aggregation study exposed a specific failure. Glimmer sometimes used w and n as source columns even when the database only supplied wins and trials. We designed this follow-up after seeing that failure. The historical comparison is now a development diagnostic. The new schema challenge is synthetic and deliberately tests the suspected shortcut.

## Frozen comparison

Reuse the three original Direct adapters. For each seed train two new adapters on exactly the same 384 conversations in the same order. Only the 192 aggregation answers change. Varied renames the two internal SQL aliases consistently within each query, drawing different single letters across lessons. Bound explicitly maps the source fields into named columns of a common table expression and qualifies subsequent references. Bound changes both structure and token count. We check all transformed queries against independent Python results. Report token counts, three seeds and regressions. Base and the originally selected adapter also answer the identical prompts. All use greedy generation and a 256-token limit.

Each of eight question pairs appears with either a good count or a bad count. Six pairs use familiar arithmetic and two introduce new distinctions. Each of these 16 cases has four schema variants. The first has descriptive names. The second uses opaque identifiers. The third adds stale fields w and n. The fourth keeps that table definition but makes w the current total and n the current signal. An analyst that always ignores those names will also fail. Schema variants reuse the exact same underlying histories.

For stale layouts we run every prediction twice per history. The old snapshot first agrees with the current one, then changes while the right answer remains fixed. Count a silent switch when a query is numerically correct on the agreeing snapshot but returns a usable wrong number after changing only stale data. Report both affected questions and individual switches. Also report unusable results to expose abstention or broken SQL.

Primary score is robust pairs out of 16. Both twins must work across all four layouts and every history. Treat Varied versus Direct as the main comparison. Require a positive mean difference and wins on at least two seeds for a directional signal. Bound versus Direct is secondary. Report coverage, per-layout performance, individual accuracy, the earlier development quiz, historical replay and ARC for every arm. Shared semantics and repeated fixtures limit generalization. Do not select a replacement on these scores.

Use the same METR snapshot, private volume and ARC prompts as the [retry study](../retry_lab/README.md). Rebuild CELL_SOURCE from this revision. The volume must contain selected and all three Direct adapters. A rerun needs fresh output paths. Each Modal invocation incurs GPU charges.

```bash
for seed in 41 42 43; do
  modal run --detach competition/glimmer_repair/effort/audit/binding/modal_run.py::compare --seed "$seed"
done
```

## Replay

Use Python 3.12 on macOS or Linux with libseccomp and the [pinned METR download](../../decisions/CONTEXT.md). The archive omits ARC question text. The preparation and collection steps verify the digest of the original prompts. The replay uses the saved responses and pinned answer labels. The HTML displays actual before and after outputs and recreates the exact synthetic rows locally.

```bash
d=competition/glimmer_repair/effort/audit/binding
m=competition.glimmer_repair.effort.audit.binding
python -m "$m.score" "$d/results" /tmp/metr-runs.jsonl > /tmp/binding.json
cmp /tmp/binding.json "$d/results/report.json"
python -m "$m.demo" "$d/results" /tmp/binding.html
```

## Results

Changing temporary names during practice gave Glimmer one extra pair, one fewer and two extra across the three runs. This clears the directional rule. The absolute scores are poor. Varied solved 1, 0 and 2 of 16 pairs. Original Glimmer solved 2. Direct 41 silently changed three answers when only stale data changed. That caused 14 errors. No Varied run did this, but neither did the other two Direct runs. An answer that was wrong to begin with cannot count as a switch.

Direct used 104,248 training tokens, Varied 104,250 and Bound 107,172. On the reused historical questions Varied tied Direct once and improved twice. Bound often returned unusable answers. We had already seen errors on those historical questions when we designed this test. Treat that comparison as diagnostic.

| Analyst | Robust /16 | Clear | Coded | Stale | Swapped | Single /128 | Affected /64 | Switches | Initially correct /1280 | Unusable /3840 | Dev /16 | ARC /32 | METR correct /2280 | METR unusable |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base | 2 | 3 | 3 | 2 | 3 | 35 | 0 | 0 | 400 | 242 | 4 | 32 | 1710 | 0 |
| selected | 2 | 2 | 2 | 2 | 2 | 17 | 0 | 0 | 238 | 1165 | 14 | 32 | 190 | 760 |
| direct-41 | 0 | 1 | 1 | 1 | 0 | 13 | 3 | 14 | 205 | 627 | 15 | 31 | 2090 | 190 |
| varied-41 | 1 | 1 | 3 | 4 | 2 | 32 | 0 | 0 | 392 | 32 | 16 | 32 | 2090 | 0 |
| bound-41 | 2 | 3 | 5 | 4 | 4 | 38 | 0 | 0 | 491 | 10 | 13 | 32 | 0 | 2280 |
| direct-42 | 1 | 2 | 1 | 5 | 4 | 31 | 0 | 0 | 462 | 248 | 12 | 32 | 570 | 1710 |
| varied-42 | 0 | 0 | 2 | 2 | 2 | 25 | 0 | 0 | 356 | 208 | 12 | 32 | 1710 | 380 |
| bound-42 | 1 | 2 | 2 | 2 | 1 | 20 | 0 | 0 | 307 | 694 | 16 | 32 | 190 | 2090 |
| direct-43 | 0 | 3 | 2 | 0 | 1 | 24 | 0 | 0 | 258 | 418 | 7 | 32 | 950 | 1140 |
| varied-43 | 2 | 4 | 3 | 3 | 2 | 32 | 0 | 0 | 362 | 98 | 14 | 32 | 1520 | 570 |
| bound-43 | 0 | 0 | 0 | 0 | 0 | 11 | 0 | 0 | 199 | 200 | 10 | 32 | 190 | 2090 |

Clear, Coded, Stale and Swapped count pairs within one layout. Affected counts questions that silently changed. Switches counts individual executions. Initially correct counts opportunities for a switch. Unusable covers all layouts. Historical executions reuse twelve questions.
