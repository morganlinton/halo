# Is a second attempt worth the tokens?

A team considering one retry needs two numbers per agent. How often does a second attempt rescue a task, and how many additional tokens does it consume on average? Both averages include tasks that skip the retry. Dividing the extra tokens by the extra success probability gives the break-even token budget per additional solved task when the probability is positive.

## Frozen protocol

We simulate policies on recorded attempts. For each task take two distinct attempts in random order. The second attempt cannot see the first. This estimates a replay under exchangeable attempts. A real agent that reads failure feedback may behave differently. There is no causal claim or recommendation to purchase a product.

Training uses 192 original workflow examples, 96 aggregation examples and 144 synthetic policy questions. Two Halo SFT targets express the same SQL calculation. Nested computes a task mean inside a subquery. Staged names ordered draws and tasks in separate common table expressions. They share example order, updates, inputs, seed, model revision and inference budget. Their lengths and syntax differ, so a difference cannot isolate the effect of naming. Report both token counts. Both use the original Halo Glimmer LoRA recipe. Each inference prompt suggests a self-join and specifies sampling, equal task weight and output shape. Greedy decoding allows 256 tokens for everyone.

The primary score is complete pairs out of 24 across three new vocabularies and 19 synthetic histories per layout. Both answers must work everywhere. The first twelve pairs rephrase practiced quantities. The remaining twelve combine thresholds, costs or verification in new ways. Report each separately. Held-out wording shares mathematical structure with practice. Python simulates policies independently of both SQL targets. Numerical tolerance is absolute or relative 1e-8. Test Staged against Nested at seeds 41, 42 and 43. Require wins at two or more seeds and a positive mean difference for a directional signal. Show all results against prompted base, the original selected adapter and the three earlier seed-41 aggregation adapters. Check the original development quiz, the preceding aggregation quiz and 32 previously inspected ARC-Easy questions for regressions. No replacement selection or tuning on these scores.

## Historical replay

Use the [pinned METR snapshot](../../decisions/CONTEXT.md). Exclude humans, unversioned tasks and rows without positive integral token counts. Pool scaffolds by alias. Require at least 30 shared versioned tasks with at least two eligible trials per agent. Deterministic hashes choose 60 alias pairs, eight shared tasks per pair and up to four trials per task. The small samples keep execution inside the SQLite limits. This diagnostic reuses a known historical source across domains. It does not estimate production rates.

Run the first eight queries from the observations layout on all 60 histories. The model only receives the schema and question. Report numerical accuracy, ranking errors and unusable outputs. For a separate decision check, precommit to an illustrative budget of 250,000 tokens per extra solve. Retry only if that budget times the predicted rescue probability exceeds predicted extra tokens. Ties stop. Reject absent, nonfinite or out-of-range values. Report coverage and wrong decisions out of the usable subset. Regret is the absolute reference surplus on a wrong decision, zero on a correct one, in token equivalents per incoming task. The 120 decisions reuse two queries per model and overlapping records. They are not independent evaluations. The interactive budget slider is exploratory.

## Reproduction

Use the same private volume as the contracts study with the selected adapter and the three seed-41 weights. For reruns use a fresh volume with those inputs. Set CELL_VOLUME accordingly. Generate ARC prompts from the pinned AI2 ARC validation revision with the existing science_questions helper. No ARC text is committed. The worker verifies a canonical prompt digest. Each Modal command incurs GPU charges.

```bash
export PYTHONPATH="$PWD" CELL_SOURCE=/tmp/retry.tar.gz ARC_PROMPTS=/tmp/arc.jsonl
python -c 'import os,pathlib; from competition.glimmer_repair.release.evaluate import science_questions; from competition.glimmer_repair.generate import dump_rows; dump_rows(pathlib.Path(os.environ["ARC_PROMPTS"]),science_questions()[0])'
git archive --format=tar.gz HEAD competition/glimmer_repair examples/sft/muse_glimmer halo jinja-templates/muse-glimmer scripts pyproject.toml > "$CELL_SOURCE"
for seed in 41 42 43; do
  modal run --detach competition/glimmer_repair/effort/audit/retry_lab/modal_run.py::compare --seed "$seed"
done
```

## Can small tests catch a bad recommendation?

Before viewing predictions we fixed the four synthetic histories in [the dashboard checker](CHECK.md). For each analyst, accept both queries together only if all eight numerical checks pass. Report which models pass, retained decisions, errors among usable decisions and lost correct decisions against the historical replay. Rejecting everything cannot count as improvement. This is a diagnostic of two known metrics. A team with the exact same schema can use the reference SQL directly.

Build the standalone examples with the following command.

```bash
python -m competition.glimmer_repair.effort.audit.retry_lab.kit /tmp/retry-check.zip
```

## Evaluate another analyst

Use Python 3.12 on macOS or Linux with libseccomp for scoring. Download the pinned METR file as described in [the context study](../../decisions/CONTEXT.md). For fresh generation use the pinned Halo image and one H200. Run either command from the repository root. Use a new output path each time.

```bash
m=competition.glimmer_repair.effort.audit.retry_lab
python -m "$m.benchmark" /tmp/metr-runs.jsonl --base --save /tmp/base-retry.jsonl > /tmp/base-score.json
python -m "$m.benchmark" /tmp/metr-runs.jsonl --adapter /path/to/adapter --save /tmp/adapter-retry.jsonl > /tmp/adapter-score.json
```

To reuse outputs, replace the model and save arguments with `--predictions /tmp/base-retry.jsonl`. For another model, call `data.prompts()` for the 48 ordered questions. Return one JSON line with id and output per question. Scores include the synthetic quiz, historical replay, dashboard checks and the two fixed policies on the same usable subset. Archived comparisons generated these 48 questions first in identical batches of four.

The reference policy recommends retrying in only 10 of 120 historical cases at the fixed budget. Always stopping gets 110 correct. We added the count of worthwhile retries found after checking this imbalance and before viewing model predictions. Keep the original budget fixed in the main results.

## Replay the archived study on CPU

The archive stores SQL prompts, all generated answers, training statistics, configs, trainer states and weight digests. ARC prompts stay outside the repository. Their order and canonical digest were checked against the pinned input before archiving. For each seed, copy the SQL portion of the original prompts to sql-prompts.jsonl. Keep the prediction files intact, including the ARC answer labels.

```bash
d=competition/glimmer_repair/effort/audit/retry_lab
m=competition.glimmer_repair.effort.audit.retry_lab
python -m "$m.score" "$d/results" /tmp/metr-runs.jsonl > /tmp/retry.json
cmp /tmp/retry.json "$d/results/report.json"
python -m "$m.demo" "$d/results" /tmp/retry.html /tmp/metr-runs.jsonl
python -m "$m.kit" /tmp/retry-check.zip
```

The demo recomputes each task contribution locally and checks that its average matches the saved decision reference. It shows derived aggregates, with no raw traces. The [handoff study](handoff/README.md) tests a change to the policy itself.

## Results

Frozen at 82263eb8. The first worker failed before training because the container could not import the archived module. The retry at 55dd85bd loaded it by path. No lessons, prompts or scoring rules changed. Three completed Modal H200 jobs trained six adapters. Nested used 123,990 tokens and Staged used 126,642. In the first table, Dev and ARC are previously inspected regression checks.

Original Glimmer and the original selected adapter each solved zero of 24 retry pairs. Nested solved 4, 3 and 1. Staged solved 0, 2 and 0. Breaking the calculation into named steps lost in every matched run. Nested cleared the base score each time but remained unreliable. The earlier development score also fell below the selected adapter in all six runs. Nested 43 missed one of the 32 science questions.

| Model | Retry /24 | Familiar /12 | New /12 | Aggregation /32 | Dev /16 | ARC /32 |
|---|---:|---:|---:|---:|---:|---:|
| base | 0 | 0 | 0 | 3 | 4 | 32 |
| selected | 0 | 0 | 0 | 0 | 14 | 32 |
| direct-41 | 0 | 0 | 0 | 18 | 15 | 31 |
| neutral-41 | 0 | 0 | 0 | 15 | 13 | 32 |
| contract-41 | 0 | 0 | 0 | 17 | 16 | 32 |
| nested-41 | 4 | 1 | 3 | 2 | 8 | 32 |
| staged-41 | 0 | 0 | 0 | 7 | 10 | 32 |
| nested-42 | 3 | 2 | 1 | 3 | 6 | 32 |
| staged-42 | 2 | 2 | 0 | 14 | 8 | 32 |
| nested-43 | 1 | 1 | 0 | 9 | 7 | 31 |
| staged-43 | 0 | 0 | 0 | 8 | 5 | 32 |

| Model | Pairs /4 | Correct /480 | Reversed | Unusable | Decisions /120 | Wrong | Found /10 | Checks | Mean loss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base | 0 | 0 | 0 | 480 | 0 | 0 | 0 | fail | — |
| selected | 0 | 0 | 34 | 300 | 0 | 0 | 0 | fail | — |
| direct-41 | 0 | 60 | 213 | 60 | 120 | 110 | 10 | fail | 287692.1 |
| neutral-41 | 0 | 0 | 102 | 120 | 120 | 10 | 0 | fail | 347.4 |
| contract-41 | 0 | 60 | 179 | 60 | 120 | 23 | 10 | fail | 2660.5 |
| nested-41 | 1 | 240 | 68 | 0 | 120 | 10 | 0 | fail | 347.4 |
| staged-41 | 1 | 180 | 82 | 60 | 0 | 0 | 0 | fail | — |
| nested-42 | 1 | 240 | 5 | 180 | 120 | 10 | 0 | fail | 347.4 |
| staged-42 | 1 | 300 | 45 | 60 | 0 | 0 | 0 | fail | — |
| nested-43 | 1 | 242 | 9 | 60 | 120 | 0 | 10 | fail | 0.0 |
| staged-43 | 0 | 0 | 18 | 420 | 0 | 0 | 0 | fail | — |

The second table covers the historical replay. Correct, reversed and unusable refer to individual SQL executions. Decisions counts usable policies. Wrong counts mistakes among those decisions. Found counts worthwhile retries identified. Mean loss is the token-equivalent shortfall per usable decision, including zero for a correct choice. The JSON also compares always and never retrying on the same usable subset.

All eleven analysts failed at least one tiny dashboard check. Requiring a pass would have rejected every recommendation, losing 557 correct decisions across the model runs. The tests diagnose bugs but provide no usable automatic approval policy here.

Nested 43 made all 120 decisions correctly. Its rescue query nevertheless gave a task with four attempts six times as much weight as a task with two. Each task contributes one ordered pair per possible ordering of two different attempts. Four attempts produce twelve orderings and two produce just two. Our original historical sample capped attempts at four. Every sampled task happened to reach that cap. Equal counts hid the mistake.

I restored all eligible attempts for those same tasks after seeing the result. This is a follow-up, not a fresh test. The same rescue query went from returning both correct rates in 60 of 60 comparisons to 3 of 60. Three retry decisions became wrong. A hand-written correction matched all 60 under both sampling rules. No additional model training produced that fix.

### Restoring every eligible attempt

This exploratory replay changes only the four-attempt cap. It keeps every earlier result intact. Each cohort retains its original eight tasks. The same saved queries run on both versions. The following table includes all analysts. Rescue counts comparisons where both rescue rates were correct. Usable and wrong refer to the 120 policy decisions. The reference recommends retrying in eight cases under the uncapped histories.

| Model | Rescue /60 | Usable /120 | Wrong among usable |
|---|---:|---:|---:|
| base | 0 | 0 | 0 |
| selected | 0 | 0 | 0 |
| direct-41 | 0 | 120 | 112 |
| neutral-41 | 0 | 120 | 8 |
| contract-41 | 0 | 120 | 26 |
| nested-41 | 3 | 120 | 8 |
| staged-41 | 0 | 0 | 0 |
| nested-42 | 60 | 120 | 8 |
| staged-42 | 0 | 0 | 0 |
| nested-43 | 3 | 120 | 3 |
| staged-43 | 0 | 0 | 0 |

```bash
d=competition/glimmer_repair/effort/audit/retry_lab
m=competition.glimmer_repair.effort.audit.retry_lab
python -m "$m.uncapped" "$d/results" /tmp/metr-runs.jsonl > /tmp/uncapped.json
cmp /tmp/uncapped.json "$d/results/uncapped.json"
python -m "$m.perfect" "$d/results" /tmp/metr-runs.jsonl /tmp/perfect.html
```

The demo selects the first wrong uncapped decision for Nested 43. We chose that model after seeing its perfect original decision score. The renderer checks the displayed correction against the reference on all 120 cohort versions.

## Check your own logs

The [offline CSV calculator](CSV.md) compares equal task weights with the mistake in the perfect-score example. It computes the two expectations directly from win counts and bills. It uses no model. The following command checks both numbers against the reference and the saved Nested 43 query on all 120 decisions under both sampling rules. Add `--export-demo /tmp` to write the two inputs for comparison 10A, then pass each CSV to the calculator with `--budget 250000`.

```bash
python -m competition.glimmer_repair.effort.audit.retry_lab.verify_csv /tmp/metr-runs.jsonl
```
