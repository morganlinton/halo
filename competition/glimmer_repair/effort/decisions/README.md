# Same totals, opposite winners

Can a SQL analyst tell whether a coding agent covers more tickets or solves the same tickets more reliably? The [original comparison](../held_out/README.md) could only test a policy that stopped after success. This follow-up changes the logging policy. Every ticket runs twice, including successful ones.

Open [the illustration](same-totals.html) locally. Each setting passes four of eight executions. One setting spreads those passes over four tickets. The other passes twice on each of two tickets. The first wins on coverage. The second wins on repeatability. Switching the histories preserves every first-run and second-run total but reverses both decisions.

The [plan](PLAN.md) and [input hashes](frozen.sha256) were committed at `194b7a77` before inference. The [public-data analysis](CONTEXT.md) separately examines how common these reversals are. Neither replaces the original contest evaluation.

See [all scores and failures](results/README.md) and the [next experiment](NEXT.md).

## Control and limits

The original training comparison changed conversation length as well as question similarity. The new control rotates the second question among four topics within each repository and schema. It preserves all first turns, all second turns as a multiset, all answers, the two-question format and the token inventory. Both two-turn conditions use 96 conversations and 64,604 tokens. The longest shuffled conversation has 729 tokens, below the 1,024 limit.

The control changes local context and the order of second answers. The saved adapters and new controls were trained in different jobs. Same-seed retraining has varied before. The probe changes both schema and task requirements. Within the probe each layout presents the same records and wording, but column names also differ. The six robust scores share examples and templates. Treat the findings as descriptive.

## Reproduce

From the checkout root use Python 3.12 for CPU replay. The isolated executor needs libseccomp on Linux. Build the probe into a fresh directory. Only prompts go to inference. The SQL references and independent arithmetic agree on all four fixtures for each question. The earlier decision replay uses the old stop-after-success contract.

```bash
m=competition.glimmer_repair.effort.decisions
python -m "$m.replay" > /tmp/replayed-decisions.json
python -m "$m.probe" /tmp/transfer/probe
python -m unittest "$m.test_decisions"
```

To rebuild the control, use the pinned Glimmer tokenizer snapshot and the prepared original corpus. The control file is named paired.jsonl because it uses the two-turn Halo recipe. The GPU command needs the six saved adapter directories described in the [original protocol](../FINAL_PROTOCOL.md). Use the pinned Hopper image on one H200. Keep the destination fresh.

```bash
python -m competition.glimmer_repair.effort.prepare /tmp/build --tokenizer /tmp/tokenizer
python -m "$m.control" /tmp/build /tmp/tokenizer /tmp/transfer/control
bash competition/glimmer_repair/effort/decisions/run.sh /tmp/transfer /tmp/adapters /tmp/outputs
python -m "$m.compare" /tmp/outputs
python -m "$m.diagnose" /tmp/outputs /tmp/decisions.html
```

The comparison counts one point per layout and metric only if both questions pass on every fixture under both phrasings. The exploratory diagnostic separately counts questions solved under both layouts, only one or neither. It also identifies wrong queries whose outputs match the other twin on every fixture. Matching outputs cannot reveal a model’s internal reasoning.
