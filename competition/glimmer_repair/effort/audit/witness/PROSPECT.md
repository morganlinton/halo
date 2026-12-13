# Do the three logs catch errors on fresh predictions?

Freeze before inference. Use DeepSeek, repair and empty-groups from a3379f57 unchanged except for schema names. The meanings and relational structure recur. All 20 prompts use new wording and renamed tables and columns. This is a transfer diagnostic within the same task family. Keep it separate from training and the final quiz.

Run original Glimmer and all six archived Halo adapters, greedy seed 41, 256 output tokens, identical instructions. Keep every answer. Report each arm's single and both-correct pair counts on 48 independent reference databases. Python and SQLite must agree on reference answers. The reference databases vary issue counts, retries, labels, outcomes and charges.

Primary denominator is distinct question ID and stripped SQL combinations that execute on all 48 reference databases but disagree on at least one. Count a catch if a query executes and gives a different value on any of the three frozen logs. Report execution failures separately. Also report any contradictions among reference passes. A finite reference suite cannot establish equivalence.

Compare coverage with the mean across all 4,960 triples of distinct seeds in each original control group. Report ranges, overlap and all misses. A descriptive win requires beating both means. Report ties and losses. The triples share data. No significance claim, checkpoint selection, retraining or changes to fixtures after seeing predictions.

From the checkout root run the following in the pinned Halo image with six verified adapter directories. Replay saved predictions locally with the second command.

```bash
python -m competition.glimmer_repair.effort.audit.witness.prospect /tmp/fresh /tmp/adapters
python -m competition.glimmer_repair.effort.audit.witness.transfer /tmp/fresh
```

## Secondary diagnostics

The original comparison counts distinct question and SQL strings. A model may repeat an old solution on a reworded prompt. As an additional check, exclude exact matches to the archived SQL after replacing the old identifiers with the new schema names and stripping outer whitespace. This is a text check. Equivalent rewrites, even a capitalization change, can survive it. Also count repeated outputs and the mistakes uniquely exposed by each of the three logs. These summaries do not affect the primary decision.

```bash
m=competition.glimmer_repair.effort.audit.witness
python -m "$m.transfer" /tmp/fresh > /tmp/transfer.json
python -m "$m.breakdown" /tmp/transfer.json
python -m "$m.inspect_transfer" /tmp/transfer.json /tmp/transfer.html
```

## Would those same twelve calls catch fresh mistakes?

Yes, on this probe. I froze the three logs before asking Glimmer and six saved Halo adapters to answer 20 reworded questions with renamed tables and columns. I checked each answer against 48 separate databases with different issue counts, retries, labels and outcomes.

The 140 answers contained 63 distinct combinations of question and SQL. Three failed to execute. Of the remaining 60, the reference databases exposed 33 mistakes. **The three frozen logs caught all 33**, including all 25 left after removing exact repeats of earlier SQL with renamed identifiers. That filter still allows equivalent rewrites. The logs agreed with all 27 reference passes. Counting repeated answers, they caught 44 of 44 runnable mistakes.

The random triples averaged 30.00 catches. Only 33 of 4,960 tied the frozen logs. Search averaged 30.50 and peaked at 32. The three logs beat both averages under the rule set before inference. The questions reuse the earlier metric meanings, and the controls share logs. This is a small transfer test within one family of tasks.

| Model | Correct questions out of 20 | Complete pairs out of 10 |
|---|---:|---:|
| Original Glimmer | 3 | 1 |
| Ordinary, seed 41 | 16 | 6 |
| Ordinary, seed 42 | 14 | 5 |
| Ordinary, seed 43 | 14 | 5 |
| Twins, seed 41 | 15 | 6 |
| Twins, seed 42 | 16 | 7 |
| Twins, seed 43 | 15 | 6 |

Twins tied ordinary training once and won twice on complete pairs. The average gain was one pair out of ten. All seeds answered the same questions. The modest difference needs replication.

**The error all six adapters shared.** An issue can receive approval on Monday and pass tests on Tuesday. Asked to count issues with both events anywhere in their history, all six required the two events on the same execution. In the Nebius log, issue A received approval on attempt one and passed on attempt three. Every adapter returned zero instead of one. Both other frozen logs let that query pass. This is query 3 in the inspector.

The protocol and prompts were committed in 141d820b before inference. The scoring implementation was committed in b1a2d99a before results were collected. The [saved predictions and scores](fresh/) allow a CPU replay. From the repository root run the following commands.

```bash
d=competition/glimmer_repair/effort/audit/witness/fresh
m=competition.glimmer_repair.effort.audit.witness
python -m "$m.transfer" "$d" > /tmp/transfer.json
diff "$d/report.json" /tmp/transfer.json
python -m "$m.breakdown" /tmp/transfer.json | diff "$d/breakdown.json" -
python -m "$m.inspect_transfer" /tmp/transfer.json /tmp/transfer.html
```

## Next experiment, prepared only

All six adapters required both signals on one execution. To practice this distinction, the new generator uses six other domains, including builds and deployments. It exports the same 24 questions and answers in ordinary and paired conversation formats. It reserves six pairs with separate wording and three different schemas. Each pair has four checks, including split evidence and an empty table. The practice and quiz share a relational pattern. Treat this as a narrow skill check. No new weights have been trained and no model has seen these quiz prompts in this study.

Generate into a new directory. Give the predictor only the quiz prompts. Score its ordered JSONL responses with the second command. Before training, match token counts and retain a broad regression check. Keep this separate from the submitted candidate and treat the completed transfer probe as development evidence for any subsequent training.

```bash
m=competition.glimmer_repair.effort.audit.witness
python -m "$m.scope_practice" /tmp/scope
python -m "$m.scope_score" /tmp/scope/quiz/tasks.jsonl /tmp/predictions.jsonl
```
