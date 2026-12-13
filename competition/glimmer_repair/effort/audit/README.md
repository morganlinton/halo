# Does a wrong number change the decision?

Read the [results](results/README.md) and [all matched comparisons](COMPARISON.md).

[Collect questions first](intake.html) if you want an independent human check. Save the HTML locally and open it in a browser. It contains no examples, model outputs or network requests. Record exposure to earlier examples. Preserve every submitted question. Before inference, agree on its meaning with the author, record exclusions and reasons, freeze synthetic fixtures, reference answers and prompts, then report all outcomes separately. Keep unanswerable questions as a separate challenge. Nobody has supplied a blind human cohort for this report yet.

## Three tests with different meanings

1. The [frozen routing quiz](PROTOCOL.md) changes both the schema and the questions. Its author had seen earlier results. Both plain and worked prompts ask one question at a time. The two examples use parcel scans. The four logs cover an easy agreement, rerouting and split evidence, a regression after success, and no approvals. Short row codes in the generator encode ticket, attempt, requested and served model initials, depth initial, green, signed and two digits of cents.
2. The dashboard asks which settings tie for best on the original 48 questions across four logs. Minimize cost, maximize counts and rates. Compare complete winner sets after rounding as requested. Ignore undefined values. An incomplete or malformed table is unusable. Partial overlap changes a tie. Two nonempty sets with no overlap recommend entirely different settings. Exact winners can hide numerical errors. This analysis is retrospective.
3. A second retrospective check fixes the SQL and changes the data. Before executing it we chose 32 more logs per project, the same logical records in both layouts, varied project size, per-setting success, review probability and prices, and a distractor repository. Every setting sees the same tickets. Retries stop at success or three attempts. Require exact tables on every log for both questions. Separately count correct tables and matching winner sets out of 1,536 executions per model. These are correlated simulations of the same 48 questions. They cannot estimate production error rates.

## Reproduce

Run at the checkout root. CPU replay needs Python 3.12 and macOS sandbox support or Linux libseccomp. Choose unused output paths.

```bash
m=competition.glimmer_repair.effort.audit
d=competition/glimmer_repair/effort/audit/results
python -m "$m.quiz" /tmp/routing-input
python -m "$m.report" "$d" > /tmp/results.json
diff "$d/report.json" /tmp/results.json
python -m "$m.decision" /tmp/dashboard.html --extra "$d" > /tmp/decisions.json
diff "$d/decisions.json" /tmp/decisions.json
python -m "$m.stress" --extra "$d" > /tmp/stress.json
diff "$d/stress.json" /tmp/stress.json
```

For live inference in the pinned Halo Hopper image, use the entry checkout on one H200. Supply the downloaded adapter directory. Repeat with plain to remove the worked examples.

```bash
m=competition.glimmer_repair.effort.audit
python -m "$m.evaluate" /tmp/base --prompt worked --base
python -m "$m.evaluate" /tmp/trained --prompt worked --adapter /path/to/checkpoint
```

The [full experiment](run.py) also needs all six exact historical adapters in directories named by method and seed. Only the selected adapter is planned for standalone distribution. Use the archived outputs for the other historical comparisons. The [training loop](../compare.sh) can produce new replicates whose weights may differ.

The complete CPU check runs with `bash competition/glimmer_repair/effort/audit/replay.sh /tmp/checked` on a fresh path. Build the second interactive page with `python -m competition.glimmer_repair.effort.audit.explore competition/glimmer_repair/effort/audit/results /tmp/routing.html`. Both pages work offline. The question collection form stores nothing until the author requests a local download.
