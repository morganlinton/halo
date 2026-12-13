# Can a four-call log expose a wrong dashboard query?

This retrospective experiment reuses the frozen routing questions and saved predictions. No model training or candidate selection uses the new logs. The original four-log scores remain unchanged.

Give two different Nebius Token Factory models the same [design brief](prompt.txt) in separate sessions. Neither sees predictions, reference SQL, earlier logs or the other model's answer. Keep the first structurally valid answer per model. Record rejected attempts and reasons. Report both separately. Never combine their logs for the one-log comparison.

Each candidate gets exactly four calls on the same tickets with identical labels. A Python calculation and SQLite must agree on every reference value. Generated content can supply only typed row values. Only previously archived model predictions enter the isolated executor.

Compare against 32 seeded random logs and 32 seeded searches. Each search takes the first of 64 random candidates maximizing how many reference pairs disagree. Search sees the definitions but no model predictions. Report the mean and range across seeds. This stronger control asks whether an inexpensive local search can do as well. All methods get one log at execution time. Their design costs differ.

Primary measure is how many distinct known runnable mistakes one log exposes. Deduplicate by question ID and stripped SQL across all ten analysts and both prompt styles. A known mistake runs on all four original logs and disagrees with a reference on at least one. Count a catch only when the new SQL result runs and disagrees. Report new execution failures separately. Also report previously passing queries contradicted by the new log. Count distinct queries and repeated outputs separately. These are diagnostic counts on synthetic inputs, not new independent model accuracy estimates.

Run from the checkout root with Python 3.12 on macOS or Linux with libseccomp. Supply a directory of JSON files, one per designer. An empty directory runs just the local controls.

```bash
python -m competition.glimmer_repair.effort.audit.witness.measure /path/to/designs > /tmp/witness.json
```

## Local comparison before any new Nebius generation

The [archive](controls.json) covers 400 recorded outputs from ten analysts under two prompts. Deduplication leaves 101 question and SQL combinations. Nine failed to run, 50 passed the original logs and 42 ran but returned a wrong result. A single random four-call log exposed 26.59 of those 42 mistakes on average, ranging from 19 to 32. The local search averaged 30.16, ranging from 27 to 34. Neither control contradicted a previously passing query. The fixed ticket and label pattern already separates the label questions in every log.

The comparison is diagnostic. Different SQL strings can express the same operation. A high catch count does not establish better training or a real-world error rate. These CPU controls use no Token Factory output. Do not attribute them to Nebius.

Rebuild the archive and inspect any exposed mistake locally.

```bash
m=competition.glimmer_repair.effort.audit.witness
d=competition/glimmer_repair/effort/audit/witness
empty=$(mktemp -d)
python -m "$m.measure" "$empty" > /tmp/controls.json
diff "$d/controls.json" /tmp/controls.json
python -m "$m.show" /tmp/controls.json /tmp/four-calls.html
```

## Nebius run on December 4

The brief and scoring rule were fixed before generation (0e89e0b3). Nebius Token Factory supplied two four-call test logs through Playground, one each from zai-org/GLM-5.4 and deepseek-ai/DeepSeek-V4.1-Flash-1017-fast. Recovery attempts are documented in the experiment record. Neither model saw candidate SQL or supplied training labels. These endpoint names are the finest versions available in the run record. Both used temperature 1, an 8192-token ceiling, plain text, no custom system message and no examples.

The Playground tabs shared state. Switching endpoints interrupted collection of the first GLM response. The initial DeepSeek send remained in the composer and its completion could not be confirmed. After browser recovery we ran each endpoint separately in an empty chat and saved the first recoverable output from each. Both were valid arrays. Only JSON whitespace changed. Neither missing attempt was scored or compared. This departs from a guaranteed first-generation comparison. Allow for up to four billable requests. The billing display had not confirmed a settled charge at collection.

| One log | Distinct errors caught / 42 | Including repeats / 112 | Newly contradicted / 50 | Execution failures among 92 runnable |
|---|---:|---:|---:|---:|
| DeepSeek Flash | 29 | 75 | 0 | 0 |
| GLM | 28 | 60 | 0 | 0 |

Both models made all ten pairs give different answers. Yet their logs exposed almost the same mistakes. DeepSeek caught 29 of 42 known errors and GLM caught 28. Local search averaged 30.16. Neither model overturned any of the 50 previously passing queries.

One query appeared 15 times. It counted tickets that requested Cedar. The question asked how many calls requested Cedar. On GLM’s log both counts were one. On DeepSeek’s log the query returned two and the correct answer was four.

After inspecting the misses, I built a follow-up log. Both tickets received approval, one never passed and the other passed before failing again. That single change of scenario exposed 11 more errors after DeepSeek, for 40 of 42 across two logs. This is a debugging demonstration on known errors. A fresh set of predictions would be needed to estimate how well the method transfers.

## Exploratory comparison with two logs

All 28 GLM catches also appeared under DeepSeek. Across the 496 unordered pairs of different seeds for each control, two random logs caught 32.73 on average (21–39) and two search logs caught 33.84 (29–40). These overlapping pairs share inputs. The targeted follow-up ties the best search pair and had access to mistakes that search never saw. The two remaining misses are catalog entries 15 and 100. No previously passing query failed on the follow-up. Keep this diagnostic separate from the blind scores and the Halo training result.

A third log catches the last two mistakes. Every call passes and neither ticket receives approval. Spending on failed calls must be zero, but query 15 returns SQL NULL. Cost per approved ticket is undefined, but query 100 returns zero. Across DeepSeek and these two targeted follow-ups, twelve synthetic calls reproduce all 42 known errors. None contradicts the 50 previously passing queries. We inspected the failures to design both follow-ups, so this measures regression coverage on the archive. It cannot predict accuracy on unseen questions.

For context, I checked every three-seed combination within each control (4,960 combinations per method). Random logs averaged 35.79 catches and peaked at 41. Search logs averaged 35.72 and peaked at 40. These combinations reuse the same 32 logs. Only the targeted method saw those failures. We then [froze the logs and tested fresh predictions](PROSPECT.md).

Replay the saved rows without a service account. The last two commands cover the exploratory analyses. Both targeted files must stay outside designs.

```bash
m=competition.glimmer_repair.effort.audit.witness
d=competition/glimmer_repair/effort/audit/witness
python -m "$m.measure" "$d/designs" > /tmp/witness.json
python -m "$m.show" --followup /tmp/witness.json /tmp/four-calls.html
python -m "$m.overlap" /tmp/witness.json
python -m "$m.repair" /tmp/witness.json | diff "$d/repair-results.json" -
```
