# Can a four-call log expose a wrong dashboard query?

This retrospective experiment reuses the frozen routing questions and saved predictions. No model training or candidate selection uses the new logs. The original four-log scores remain unchanged.

Give two different Nebius Token Factory models the same [design brief](prompt.txt) in separate sessions. Neither sees predictions, reference SQL, earlier logs or the other model's answer. Keep the first structurally valid answer per model. Record rejected attempts and reasons. Report both separately. Never combine their logs for the one-log comparison.

Each candidate gets exactly four calls on the same tickets with identical labels. A Python calculation and SQLite must agree on every reference value. Generated content can supply only typed row values. Only previously archived model predictions enter the isolated executor.

Compare against 32 seeded random logs and 32 seeded searches. Each search takes the first of 64 random candidates maximizing how many reference pairs disagree. Search sees the definitions but no model predictions. Report the mean and range across seeds. This stronger control asks whether an inexpensive local search can do as well. All methods get one log at execution time. Their design costs differ.

Primary measure is how many distinct known runnable mistakes one log exposes. Deduplicate by question ID and stripped SQL across all ten analysts and both prompt styles. A known mistake runs on all four original logs and disagrees with a reference on at least one. Count a catch only when the new SQL result runs and disagrees. Report new execution failures separately. Also report previously passing queries contradicted by the new log. Count distinct queries and repeated outputs separately. These are diagnostic counts on synthetic inputs, not new independent model accuracy estimates.

Run from the checkout root with Python 3.12 on macOS or Linux with libseccomp. Supply a directory of JSON files, one per designer. An empty directory runs just the local controls.

```bash
python -m competition.metric_twins.effort.audit.witness.measure /path/to/designs > /tmp/witness.json
```

## Local comparison before any new Nebius generation

The [archive](controls.json) covers 400 recorded outputs from ten analysts under two prompts. Deduplication leaves 101 question and SQL combinations. Nine failed to run, 50 passed the original logs and 42 ran but returned a wrong result. A single random four-call log exposed 26.59 of those 42 mistakes on average, ranging from 19 to 32. The local search averaged 30.16, ranging from 27 to 34. Neither control contradicted a previously passing query. The fixed ticket and label pattern already separates the label questions in every log.

The comparison is diagnostic. Different SQL strings can express the same operation. A high catch count does not establish better training or a real-world error rate. These CPU controls use no Token Factory output. Do not attribute them to Nebius.

Rebuild the archive and inspect any exposed mistake locally.

```bash
m=competition.metric_twins.effort.audit.witness
d=competition/metric_twins/effort/audit/witness
empty=$(mktemp -d)
python -m "$m.measure" "$empty" > /tmp/controls.json
diff "$d/controls.json" /tmp/controls.json
python -m "$m.show" /tmp/controls.json /tmp/four-calls.html
```
