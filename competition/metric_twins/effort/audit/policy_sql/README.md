# Can Glimmer write the policy while SQLite handles the bookkeeping?

The [handoff test](../retry_lab/handoff/README.md) exposed a failure. None of 17 models solved a full pair in both phrasings. One query returned a count of wins when asked for a token bill. This follow-up uses newly written questions. Handoff results are diagnostic evidence only.

## The intervention

A caller maps six source names once per schema. Both interfaces receive the same mapping, policy question, sampling assumptions, worked example and output budget. Raw asks for complete SQLite. Projection asks for a single SQL expression over one of two virtual tables. The model must decide who goes second, which event triggers the backup and what to measure. The helper has no question text or answer key. It expands the chosen table and expression into ordinary SQLite. It handles the join, excludes identical attempts, averages possible draws per ticket and weights tickets equally per starter. All predicted SQL runs in the isolated evaluator.

For example, the following rule charges a backup from the other team only on an opening miss. Its value excludes the opening bill.

```sql
SELECT (1-ok1)*cost2 FROM switch_draws
```

The helper assumes two agents, binary outcomes, positive token counts, matched tickets and at least two attempts per agent and ticket. It assumes ordered uniform draws without replacement for the same agent, independent draws for a switch and equal ticket weights. It cannot infer those choices from a production database. Invalid projections fail. A team that already knows its policy can write the rule directly.

## Protocol frozen before inference

Use a two-by-two comparison. Run original Glimmer with each interface. Train separate Raw and Projection Halo adapters at seeds 41, 42 and 43. Each sees the same 192 original examples and 192 policy lessons, shuffled identically. The interface changes the instructions, worked SQL and answer length. Updates and examples match. Report actual token counts. Compare each adapter with base under its own interface to separate training gains from the helper. Compare the two gains descriptively. Do not attribute a helper-only improvement to training.

Primary score is robust pairs out of 32. Each combines one layout, one backup relation and one of eight paired metrics. Both meanings in both phrasings must return both correct numbers on all 16 histories. A stricter score requires the same success across layouts and relations. The first four distinctions reuse familiar operations. The other four introduce new combinations including a boundary, net reward, choosing by price and a refund. These are authored within the project. They share concepts with practice. No result estimates broad SQL ability.

Call post-training useful for Projection only if it beats prompted base Projection in at least two seeds and on average. Call the combined system stronger than trained Raw only under the same paired win and mean rule. Report every result including invalid answers and losses on the original development and science checks. Base runs once per interface. All policy predictions use greedy decoding, batch four, seed 41 and a 256-token cap. No later selection on these scores.

Replay all questions from the first layout on the same 60 historical comparisons as the [retry study](../retry_lab/README.md). Report numerical accuracy, unusable answers and ranking changes. These are 64 questions reused on overlapping historical records. The extracted token counts are illustrative. There is no causal claim about a real handoff. Keep this secondary evidence separate from the fresh synthetic test.

Use the same ARC_PROMPTS input, pinned METR file, CELL_VOLUME and CELL_SOURCE archive recipe as the retry study. Rebuild the archive from this revision. Each Modal invocation incurs GPU charges.

```bash
for seed in 41 42 43; do
  modal run --detach competition/metric_twins/effort/audit/policy_sql/modal_run.py::compare --seed "$seed"
done
```

## Try the helper without a model

Supply the table name followed by the agent, ticket, unique run ID, binary win and token columns. Use simple distinct unquoted identifiers. The translator prints SQL. It does not execute it or guarantee semantic correctness. Inspect generated queries and use an isolated read-only executor. The helper assumes complete matched histories with two agents and at least two trials per ticket and agent.

```bash
m=competition.metric_twins.effort.audit.policy_sql
echo 'SELECT cost1 + (1-ok1)*cost2 FROM switch_draws' | python -m "$m.compile" logs bot ticket run_id won tokens
```

## Score or reproduce

Use the [pinned historical file](../../decisions/CONTEXT.md). Replay needs Python 3.12 on macOS or Linux with libseccomp. The archive contains SQL prompts, all predictions, references in code, training configs, trainer states and weight hashes. ARC question text is omitted. Its prompt digest is checked at preparation and collection.

```bash
d=competition/metric_twins/effort/audit/policy_sql
m=competition.metric_twins.effort.audit.policy_sql
python -m "$m.score" "$d/results" /tmp/metr-runs.jsonl > /tmp/policy-report.json
cmp /tmp/policy-report.json "$d/results/report.json"
```

For fresh inference in the pinned Halo image use a single H200 and choose either interface. Supply a new output path. To grade another analyst on CPU, replace the model and save arguments with `--predictions /tmp/answers.jsonl`. Use the 128 ordered id and output entries corresponding to `design.prompts(interface)`.

```bash
python -m "$m.benchmark" projection /tmp/metr-runs.jsonl --base --save /tmp/base-projection.jsonl
python -m "$m.benchmark" projection /tmp/metr-runs.jsonl --adapter /path/to/projection-adapter --save /tmp/trained-projection.jsonl
```

## How far could copying a lesson get?

As a diagnostic we tried all 16 practice expressions with both backup choices on every synthetic history. We allowed an oracle to choose whichever unchanged expression worked best for each question. That can solve all 16 familiar pairs, none of the 16 new pairs and none of the eight [interface swap](crossover/README.md) pairs. This rules out copying a whole practice expression as an explanation for success on those new items. A model could still reuse fragments or familiar patterns. Several familiar questions are deliberate paraphrases. Keep them separate when discussing transfer.

```bash
python -m competition.metric_twins.effort.audit.policy_sql.copy_ceiling > /tmp/copies.json
cmp /tmp/copies.json competition/metric_twins/effort/audit/policy_sql/copy_ceiling.json
```
