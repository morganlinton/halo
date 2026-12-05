# Do the three logs catch errors on fresh predictions?

Freeze before inference. Use DeepSeek, repair and empty-groups from a3379f57 unchanged except for schema names. The meanings and relational structure recur. All 20 prompts use new wording and renamed tables and columns. This is a transfer diagnostic within the same task family. Keep it separate from training and the final quiz.

Run original Glimmer and all six archived Halo adapters, greedy seed 41, 256 output tokens, identical instructions. Keep every answer. Report each arm's single and both-correct pair counts on 48 independent reference databases. Python and SQLite must agree on reference answers. The reference databases vary issue counts, retries, labels, outcomes and charges.

Primary denominator is distinct question ID and stripped SQL combinations that execute on all 48 reference databases but disagree on at least one. Count a catch if a query executes and gives a different value on any of the three frozen logs. Report execution failures separately. Also report any contradictions among reference passes. A finite reference suite cannot establish equivalence.

Compare coverage with the mean across all 4,960 triples of distinct seeds in each original control group. Report ranges, overlap and all misses. A descriptive win requires beating both means. Report ties and losses. The triples share data. No significance claim, checkpoint selection, retraining or changes to fixtures after seeing predictions.

From the checkout root run the following in the pinned Halo image with six verified adapter directories. Replay saved predictions locally with the second command.

```bash
python -m competition.metric_twins.effort.audit.witness.prospect /tmp/fresh /tmp/adapters
python -m competition.metric_twins.effort.audit.witness.transfer /tmp/fresh
```
