# Can an AI analyst tell when another coding attempt is worth paying for?

A team sees each task once on its backlog. Its log can contain many attempts at the same task. If an analyst gives every possible pair of attempts a vote, the most repeated tasks dominate the answer. That distinction changed which retries looked worth their cost.

## When should the analyst spend more tokens?

On the [longer SQL check](prompt_check/channel/README.md), original Glimmer got 29 of 32 changed requests right. The selected adapter got 13. A [retrospective replay](prompt_check/channel/ROUTING.md) tried the adapter first, checked the result on ten trusted rows and sent mismatches to original Glimmer with more room to think. It got 30 right and used fewer generated tokens.

The [prospective repeat](prompt_check/channel/confirm/README.md) kept that rule fixed. Both short models followed by an exact check got 29 of 32 right. Always going long got 28. Starting with original Glimmer used the fewest generated tokens among these three options. This supports further study of the check. It does not establish a training advantage for routing.

Changing the trusted example affected accuracy. With original Glimmer first, 52 of 128 examples met all targets. Requiring agreement on two examples met them for 6,208 of 8,128 combinations. The [sensitivity replay and zero-rate demo](prompt_check/channel/confirm/README.md#how-much-does-the-example-matter) reuse the same predictions.

## What post-training changed

[Original SQL quiz](../held_out/README.md). The preselected ordinary adapter solved 14 of 24 pairs, up from four. Its 36 correct individual answers survived [26,730 more databases](log_sweep/README.md). A [ten-row log](log_sweep/six/README.md) exposed all 153 known runnable mistakes across the original and worked comparisons. The [fresh check](log_sweep/six/fresh/README.md) shows why that last result is easy to overstate. Most mistakes there were visible from missing settings or extra columns alone.

[Prompt sensitivity](prompt_check/README.md). Moving the output instruction and clarifying the column count took original Glimmer from zero to 31 correct answers out of 64. The selected model went from four to 39. Both struggled when the metric changed. The [longer generation test](prompt_check/channel/README.md) also lets the model choose whether to calculate internally. Earlier comparisons requested a direct answer.

[Checking a proposed query](policy_sql/clarify/verifier/README.md). We trained nine separate arithmetic verifiers. A worked example sometimes pulled their answers toward irrelevant numbers. The [backup switch](prompt_check/switch/README.md) changes a real bill and a decoy independently. Training helped with direct answers. Related pairs failed to beat the controls consistently. Allowing a short calculation narrowed the gap.

[Four-row comparison](policy_sql/equivalence/README.md). Under a specific sampling rule we can construct a tiny counterexample whenever two supported formulas disagree on their exact average over a finite set of allowed prices.

## Reproduce the example on a CPU

Use Python 3.12 on macOS or Linux with libseccomp. Start at the repository root. The only download below is the pinned public METR Time Horizon 1.1 file. The replay checks its SHA-256. Use a fresh output directory. Open its index.html in a browser.

```bash
curl -fsSL https://raw.githubusercontent.com/METR/eval-analysis-public/52cb829c7a2efb2d659285c4b1768d191d97f8d2/reports/time-horizon-1-1/data/raw/runs.jsonl -o /tmp/metr-runs.jsonl
m=competition.glimmer_repair.effort.audit
python -m "$m.gallery" /tmp/metr-runs.jsonl /tmp/metric-gallery
python -m "$m.replay_studies" /tmp/metr-runs.jsonl
python -m "$m.replay_checks"
```

The gallery checks the displayed correction and both sampling rules. The longer replay runs the archived answers through SQLite again and compares the study reports and the exploratory replay byte for byte. It checks consistency of recorded adapter hashes and completion of training. It does not download weights or rerun inference. The second replay covers the compact log and prompt comparisons without METR. The much longer enumerations have separate commands in their study pages. Each study links the training or prediction commands and measured results.

For a quick check without downloading anything, try the [CSV calculator](retry_lab/CSV.md). To test dashboard SQL directly, use the [four small histories](retry_lab/CHECK.md).

## What broke

One retry model, Nested 43, made all 120 decisions correctly. Its rescue query pooled possible pairs across tasks. Our first sample capped attempts at four, and every sampled task reached the cap. That hid the mistake. Restoring all eligible attempts for those same tasks took the number of comparisons with both rescue rates correct from 60 to three. Three decisions changed from correct to wrong. A hand-written fix averaged within each task first. It returned both rates correctly in all 60 comparisons under both sampling rules.

We chose this example and restored attempts after inspecting results. Only two queries drive the decisions. The 60 comparisons overlap, always stopping already gets 110 decisions right in the capped sample, and the public logs cover several domains. We simulate another random draw without feedback. These numbers cannot tell a team how much a live retry would save.

## Experiments in order of the questions they address

| Question | Protocol commit | Evidence |
|---|---|---|
| Does naming the metric in an SQL comment help? | aa0091c1 | [Aggregation](contracts/README.md). Contract solved 17 of 32 in each run. Only nine successes persisted across seeds. The advantage over plain SQL was small. |
| Can the model price another attempt? | 82263eb8 | [Retries](retry_lab/README.md). Nested solved 4, 3 and 1 of 24 pairs. Staged solved 0, 2 and 0. A worker import fix followed in 55dd85bd. |
| What if the backup changes agents? | 0ff0ff19 | [Handoffs](retry_lab/handoff/README.md). None of 17 analysts solved a complete pair. |
| Does changing temporary names in practice prevent stale reads? | 441a7c4c | [Column names](binding/README.md). Small gains across seeds. Original Glimmer still matched the strongest Varied score. |
| What if software handles joins and task weights? | 76521e01 | [Policy SQL](policy_sql/README.md). Compare training with prompted base under each interface. |
| Does the gain survive a change of interface? | f144eef5 | [Interface swap](policy_sql/crossover/README.md). The same seven models answer new pricing questions both ways. |
| Can more varied practice teach new combinations? | a4c742d6 | [Variety](policy_sql/variety/README.md). Individual answers improved in every seed. Only one distinction ever passed completely. |
| Can one exact reply select a better query? | 638a1a02 | [Clarification](policy_sql/clarify/README.md). A simulated reply helped two seven-model panels. |
| Does training add anything with equal numbers of attempts? | b41ef9dc | [Equal budgets](policy_sql/clarify/transfer/README.md). Every checkpoint gets three attempts and at most one reply. |

These are follow-ups to the [original comparison](../held_out/README.md). The selected adapter remains the ordinary seed 41 model chosen on development data. Each follow-up addresses a weakness seen earlier. Repeated development, historical and science checks are diagnostics. The project authors supplied the new questions. Similar operations, common prompts and shared histories limit independence. We make no claim of a general improvement in SQL reasoning.

Halo trained all new adapters on Modal using the pinned Glimmer model and image. See [platform use](../PLATFORMS.md) and [image checks](retry_lab/image_checks.json). The [historical data notes](../decisions/CONTEXT.md) explain provenance and sampling limitations.

## Rebuild the exact lessons

This CPU command writes thirteen training files outside the checkout and checks their hashes against all 39 training records. The original system turn is included. No tokenizer or network is required. The second command shows how to retrain one arm on an H200 in the pinned Halo image. It downloads the pinned public model, uses the official recipe and writes a new checkpoint. The trainer's vanilla argument selects the single-turn file and accumulation setting. The directory selects the actual lessons.

```bash
python -m competition.glimmer_repair.effort.audit.export_lessons /tmp/metric-lessons
python -m competition.glimmer_repair.muse.train vanilla 41 /tmp/metric-lessons/policy_sql/projection /tmp/metric-projection
```

Use the [single-model policy benchmark](policy_sql/README.md) to score a new checkpoint. Training can vary across runs. Only the archived prediction replay is expected to match byte for byte.
