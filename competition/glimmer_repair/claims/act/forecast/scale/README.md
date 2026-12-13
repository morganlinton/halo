# Predict, compare and repair on a larger corpus

## Frozen design

The training set has 419 pairs, development has 48 and final has 179. Each pair changes a request about the same two Python functions. The four installations include two already working helpers, either one working alone and neither working. On the last installation both directions have identical dependencies. A faulty helper may insert a tilde before each occurrence of a character up to three times through nested transformations. Correct wrappers must undo the effect and implement the request. Punctuation includes Python quoting traps. All starter checks pass and the prompt supplies no expected output.

Nebius Token Factory generated [paired proposals](proposals.json). Each batch includes its model label and verbatim generation prompt. The independent checker saw the two texts and the list of possible meanings without the assigned label. Recreate its prompt by appending the JSON arrays in the listed ID order, one per line. IDs are zero-based batch and row numbers. DeepSeek checked other teachers and Qwen checked DeepSeek. The export stores accepted response shapes and classifications, excluding intermediate reasoning. Endpoint aliases can change. Reproduction uses the saved outputs.

The selector checks prior tracked project JSON and JSONL at 7229a27f, rejects repeated tool pairs, exact normalized prompts, similar four-word shingles (Jaccard at least 0.72), invalid slots and disagreement with the second teacher. It draws new punctuation, digit and uppercase literals until both ordered operations are unused. This screens near duplicates heuristically. It cannot prove that every natural-language rendering is unambiguous. Operation families 7–11 occur only in final. They combine transformations seen individually during training. Keep final.json and proposals.json outside training archives.

The scripted teacher solves every installation before use. It derives a patch from the observed string, probes again and checks. The grader compares the composed helper and wrapper to a reference on all strings in the restricted language using finite-state equivalence. Source prose never reaches an interpreter. The independent string oracle checks representative inputs. See selection.json and solvable.json.

## Comparison

Use Halo's pinned Glimmer LoRA recipe, one H200 per fit, seeds 503, 547 and 593. Plain probes directly. Plan predicts a transformation first. Compare adds explicit mismatch bits. All three see identical inference instructions and tools, seven actions and 48 generated tokens per action, greedy decoding in batches of 24. Training uses both requests and one balanced installation per pair. All arms see every demonstration. Repeated decisions equalize formatted tokens within 1%. Supervised tokens and optimizer steps differ. See training.json. Two passes over compare are a separate dose experiment. Original Glimmer uses the same decoder.

Primary comparison is one-pass compare against one-pass plain on the 179 held-out pairs. A pair succeeds only when both requests finish correctly on all four installations, with CHECK and DONE. Require a positive mean paired gain, improvement in at least two seeds, no pooled increase in false stops and a positive lower bound in a paired 95% bootstrap interval. Resample whole request pairs with replacement within each of the five operation families, keeping seeds and installations together. Use 10,000 draws and seed 673. This estimates uncertainty for more tickets from these families. Report each family and seed, verified finishes, wrong stops, timeouts and untouched working controls. Treat runs with hidden observations, additional passes and plan alone as secondary. Freeze candidates before opening final. Never tune on final scores.

## Commands

Run from the checkout. Selection needs Git history. Preparation and GPU commands use the pinned image and model in the parent study. Training reads train.json only. Use a fresh output directory for each command that creates data. For original Glimmer omit the weights option. For the dose experiment add `--passes 2` to fit.

```sh
m=competition.glimmer_repair.claims.act.forecast.scale
d=competition/glimmer_repair/claims/act/forecast/scale
python -m "$m.build" "$d/proposals.json" /tmp/selected
python -m "$m.teacher"
python -m "$m.teacher" --prepare /tmp/practice
python -m "$m.run" fit /tmp/run compare 503
python -m "$m.run" evaluate /tmp/dev dev --weights /tmp/run/compare-503
python -m "$m.run" verify /tmp/dev dev
python -m "$m.run" evaluate /tmp/final final --weights /tmp/run/compare-503
```

## Frozen candidates and replay

Evaluate original Glimmer and five recipes at each of seeds 503, 547 and 593. Plain and compare each get one pass and two passes. Plan gets one pass. The second pass reshuffles the first pass and continues the same schedule. Compare both doses against their own ordinary controls. One pass remains primary. Every checkpoint goes to final regardless of development rank. A separate prompted baseline may illustrate sensitivity to tool syntax. Report it separately.

Run `python -m competition.glimmer_repair.claims.act.forecast.scale.report competition/glimmer_repair/claims/act/forecast/scale/results final` once all traces are present. Replace final with dev for development. The report replays each action, checks feedback, rejects incomplete sessions and recomputes the paired interval. The five family omissions show sensitivity to the mixture of tasks.

## Controls added after the original development run

Original Glimmer timed out in all 384 development episodes, often echoing the action grammar. The secondary prompted control adds a syntax illustration and explicit advice about undoing helper behavior. Run `python -m competition.glimmer_repair.claims.act.forecast.scale.prompted /tmp/guided dev`. Repeat with the same instructions and the seed 503 plain, plan and compare adapters. Keep these scores separate from the frozen comparison.

In the external review experiment, eight Nebius endpoints receive the development requests with both helpers faulty, plus the current probe outputs. Each proposes two wrapper expressions and decides whether to sign off. This is a one-shot review task. Report malformed outputs, abstentions and missing reviewer predictions. A guard flags disagreement between the proposed wrappers on the visible probe and a separately predicted output. Compare the teacher's own prediction with Glimmer's first PLAN. Only grading uses exact equivalence against the reference. One probe can miss errors. External responses never enter training.

For each direction (0 and 1), run `python -m competition.glimmer_repair.claims.act.forecast.scale.external /tmp/external /path/to/key 00 0` with the corresponding last argument. These optional live calls use Nebius credits. The first batch allowed 4,096 tokens including reasoning. After frequent truncation, repeat all eight models on the first 12 pairs sorted by hash with `--pairs 12 --limit 16384` in a separate directory. Retain both batches. Recompute scores with `python -m competition.glimmer_repair.claims.act.forecast.scale.review responses.jsonl.gz reviewer-dev.jsonl.gz`.

After seeing repeated PLAN actions on development, we added two secondary controls before final inference. The first uses `scale.prompted --stateful` to remind the agent which actions make sense given its own history. Compare original and the three seed 503 one-pass adapters. The second gives the model's first PLAN to a fixed controller. It infers an inverse from the observed helper output, composes that inverse with the prediction, then probes and checks before stopping. It abstains on missing plans or ambiguous inverses. The controller knows the synthetic helper family. Score this hybrid separately from autonomous repairs.

Run `python -m competition.glimmer_repair.claims.act.forecast.scale.control path/to/guideddev.jsonl.gz dev`. Original Glimmer with the static syntax guide finished zero development installations itself. The controller using those same predictions verified 376 of 384, falsely finished two and abstained on six. It solved 47 of 48 whole pairs. This motivated reporting the contribution of the action loop separately from interpretation.

We extended the longer external reasoning budget to the other 36 development pairs after seeing many truncated short replies. The family sign-flip sensitivity check flips all paired differences in each operation family together and enumerates every assignment. It supplements the prespecified within-family interval. With five families the smallest possible two-sided probability is 0.0625.

## Candidate choice

Before reading any final predictions, we selected one-pass plan, seed 503, for the private package. The prediction-only arm verified 384, 380 and 380 of 384 development installations. Ordinary verified 376, 376 and 375. We use the first listed seed for packaging and report all seeds. This secondary comparison grew out of development. The original comparison with explicit disagreement labels stays primary. Final inference had started when we recorded this choice.

Run `bash competition/glimmer_repair/claims/act/forecast/scale/compare.sh /tmp/repair-eval /tmp/selected` for full original and adapter inference. The adapter directory needs its recorded weights.sha256. The score counts every installation. A whole pair requires eight verified finishes. Report targeted edits and final observations separately because verified alone only requires correct final behavior, CHECK and DONE.

Run the checks module with dev or final to replay available prompt variants and two additional policies. The scripted controller uses task-specific knowledge to translate a prediction into edits. The retrospective reviewer can withhold a claim but earns no repair credit. Its prediction comes from the first action, before any helper output. Report rejected correct claims alongside intercepted errors.

## A passing test with a one-character counterexample

Run `python -m competition.glimmer_repair.claims.act.forecast.scale.example` from the checkout. This replays a held-out failure from the explicit comparison arm at seed 503. The user asks for two changes. The prediction captures only the prefix rule. Both repaired wrappers match that prediction and pass CHECK. The independent checker finds the input `I`. Both wrappers return `I` when the request requires `4`.

After seeing this failure we added the agent's own first prediction and the selected prediction adapter to the retrospective reviewer table. The table also reports the previously specified guided original and comparison reviewers. A missing prediction withholds approval. Filtering claims cannot recover unfinished work.

## Other agents' claims

Eight Nebius models each see the same development request and one probe of two installed helpers. They propose a prediction, two return expressions and a sign-off bit. The checker compares the composed functions with the requested behavior. A reviewer sees the request before the helper outputs and predicts independently. A disagreement with either final output flags a claim. We also test each author's own prediction. Report false alarms, missed errors and malformed answers. Each reviewer shares the same replies.

Run the external module with an output directory, a local key file, installation 00 and direction 0 or 1. Repeat both directions with `--limit 16384` in a separate directory. The mixed condition uses the longer limit on 01 and 10, where one wrapper already works. We expanded that condition in blocks of 16 development pairs. Teacher samples can vary. The archived replies support exact replay via `python -m competition.glimmer_repair.claims.act.forecast.scale.external_report short`, substituting long or mixed for the other conditions. Truncated replies stay in the denominator.

## One more probe

After seeing the longer two-broken-helper results and before scoring mixed installations, we fixed this diagnostic. First check the public probe against the independent prediction. For claims that pass, try one more input. The simple control reverses the public input. The alternative enumerates public helper hypotheses consistent with the observed outputs. Compose each with the proposed patch. Search for the shortest string where a composition disagrees with the prediction, breaking ties lexically. Fall back to reversal if none exists. Run the chosen input against the actual wrappers. Only a real mismatch can reject an initially accepted claim.

Selection uses the predicted function, visible patch and public probe. It has no access to the reference function or actual installed layers. It exploits this benchmark's restricted operation language and helper contract. Report wrong and correct claims retained by each policy, including results for the guided original reviewer. The mixed condition uses the same development requests with changed installations. Treat it as a diagnostic. Run the challenge module with short, long or mixed.

## What the extra input found

In the longer development run, MiniMax-M3 signed off on ticket 22d67803c483d1, direction 0, installation 00. Both wrappers should change every closing brace to 7 and preserve everything else. Both passed the initial probe and its reversal. The proposed patch also stripped tildes before a 7. The challenge selected the two-character input `~7`. Both returned `7`. The request required `~7`.

We also applied this rule retrospectively to the final repair traces after seeing failures there. Run the transfer_check module. It reconstructs the initial helper outputs with identity wrappers, reads the visible final expressions, selects an input and probes the repaired behavior. The reviewer receives no reference expression. This grants review a separate probe budget beyond the original agent turns. A withheld finish earns zero credit. For a whole pair, all eight verified finishes must survive. Original Glimmer uses the extra syntax guide for its independent prediction. The comparison changes both the reviewer and its prompt.

## Replay from the entry checkout

Run `python -m competition.glimmer_repair.claims.act.forecast.replay_studies` for the selected comparison. Add `--all` to replay the other December studies. These commands use recorded actions on CPU. To regenerate the selected training rows in the pinned image, run `python -m competition.glimmer_repair.claims.act.forecast.scale.run prepare /tmp/practice plan 503` with a fresh output path.

Run `python -m competition.glimmer_repair.claims.act.forecast.scale.probe_demo` for a single counterexample. The transfer check applies this probe retrospectively to saved finishes. The cross-dose contrast was added after seeing the second pass. It compares two comparison passes against one ordinary pass and uses unequal training budgets.

### Running with the upstream checkout

The entry supplies a [public adapter](https://huggingface.co/morganlinton/muse-glimmer-30b-code-repair) and a task evaluator. Upstream Halo has neither. For a side-by-side checkout, export the evaluator from the entry once, then point both checkouts at that same copy. Mount the selected adapter directory at /tmp/selected. Use a fresh output directory for each run.

```sh
mkdir /tmp/repair-tools
git archive HEAD competition/glimmer_repair | tar -x -C /tmp/repair-tools
export PYTHONPATH=/tmp/repair-tools
python -m competition.glimmer_repair.claims.act.forecast.replay_studies
bash /tmp/repair-tools/competition/glimmer_repair/claims/act/forecast/scale/compare.sh /tmp/repair-eval /tmp/selected
```

We tested CPU replay and evaluator argument parsing from the clean upstream base with the exported tools. The full GPU rehearsals used the entry checkout. The original Glimmer arm loads the pinned model directly. The trained arm additionally checks and loads the adapter. Both arms need the model files available.

### Retrospective retry

After examining the original results, we fixed four policies for all fifteen writers. Keep the original finish, require a passed check and the independent challenge, give rejected finishes one fresh scripted repair attempt, or additionally require agreement from two prediction adapters on all inputs. Exclude the writer from the vote. Guided original Glimmer supplies the first-turn prediction. The retry gets a fresh action budget and must pass the same review. Timeouts stay unresolved. Compare wrong finishes, correct finishes withheld, genuine repairs and regressions. This analysis uses previously examined tickets and additional inference and tools. Run `python -m competition.glimmer_repair.claims.act.forecast.scale.retry_review`.

### Fresh transfer check

Before generating any answers we fixed four new pairs of operation sequences and four literal sets per pair. The scripted teacher must solve both directions on all four installations. This gives 16 pairs and 128 attempts with familiar primitives, new combinations and new requests. The writer is the previously selected seed 503. The reviewers are guided original Glimmer and prediction seeds 547 and 593. They see only the initial request and starter, which are identical across installations. We reuse their prediction across those installations. Compare all four policies from the retrospective retry. The main safety outcomes are wrong finishes, wrong finishes repaired, and previously correct work lost. Report whole pairs and abstentions too. Count only completed evaluations.

Run `python -m competition.glimmer_repair.claims.act.forecast.scale.fresh --teacher-only` to verify solvability. For fresh inference add `--generate /tmp/weights --out /tmp/fresh` without the teacher flag. The directory needs plan-503, plan-547 and plan-593, each with its weights and adapter config. The script checks the weight digests. Fit each with the same plan recipe and corresponding seed. A completed run can replay its four action files on CPU. The archived writer is incomplete, so use fresh_control below for the recorded diagnostic.

### Selected training recipe

Use the image digest in [the image check](../december_verification.json) on one H200. Set `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` and run from the checkout. The trainer reads the pinned upstream Glimmer recipe, regenerates paths and checks the training digest before launching Halo. The [portable YAML](selected.yaml) shows the same settings with fixed example paths. The archived config records the actual worker paths.

```sh
python -m competition.glimmer_repair.claims.act.forecast.scale.run fit /tmp/repair-fit plan 503
bash competition/glimmer_repair/claims/act/forecast/scale/compare.sh /tmp/refit-eval /tmp/repair-fit/plan-503
```

For the manifest's single-model command, leave GLIMMER_REPAIR_ADAPTER unset for original Glimmer. Set it to the selected adapter directory for the trained run. Use a fresh output directory each time. Greedy decoding fixes the action choice. Repeated scoring of one adapter measures replay stability. The distinct training seeds are separate fits.

For the upstream checkout, export the evaluation package as described above and set GLIMMER_REPAIR_ROOT to /tmp/repair-tools. The manifest comparison command reads that location. Public access to the selected weights and datasets awaits release.

The optional command `python -m competition.glimmer_repair.claims.act.forecast.scale.verify_fit /tmp/prefix --steps 20` runs the same fit and deliberately stops it early. It prints the measured prefix and exits nonzero on numerical drift. The [recorded prefix](results/fit-prefix.json) compares rounded trainer output with the [original history](results/plan1-503/trainer_state.json). This check cannot establish the score of a full retrain.

A separate diagnostic uses only the three complete first-turn predictions. We added this check during inference, before scoring, because the writer might hit its time limit. Start every installation from its original state. Apply the same scripted repair and challenge with each prediction separately. Also require agreement between guided original and both prediction adapters. Withholding every answer gives zero coverage. Report wrong, verified, withheld and whole pairs together. Run `python -m competition.glimmer_repair.claims.act.forecast.scale.fresh_control`.

The fresh writer timed out. The partial log contains all initial actions and 54 completed episodes. The planned full retry comparison has no score. The diagnostic also reports two exploratory rows added after scoring, majority agreement and the selected writer's initial prediction with the same script. To collect a new complete run, use an empty output directory. Keep it separate from the archived partial run. The original diagnostic replays the archived files.

### External prediction check

After scoring the fresh controls we asked DeepSeek V4.1 Flash 1017 fast on Nebius to predict from the same initial guided messages. It sees no feedback or labels. The small check allows 2,048 output tokens. An invalid or missing plan earns no approval. Compare the external prediction by itself and as a required second opinion for guided original or the selected prediction. All use the same script. The random control counts subsets of guided requests that would approve exactly as many installations as unanimity. It keeps each request's installations together.

For the larger retrospective check we fix the following comparison before collecting predictions. Use all 358 original evaluation requests with 1,280 output tokens each. Replay the selected writer with DeepSeek as reviewer and one scripted retry. Also require both other prediction seeds to agree. Report every outcome including timeouts. Compare against the same replay with guided original as reviewer. This tests an external dependency and costs an additional model call per request. The original safety test, selection and weights remain fixed.

Replay the saved predictions without any provider account. The fresh_control command reads the diagnostic archive. A new full writer run has a different filename and must go in a separate directory.

```sh
m=competition.glimmer_repair.claims.act.forecast
python -m "$m.scale.fresh_control"
python -m "$m.scale.fresh_control" --random-control
python -m "$m.measurements"
python -m "$m.replay_studies" --all
```

Only a new external collection needs Nebius credentials. Set KEY_FILE to an owner-readable file outside the checkout and use a new private scratch directory per split. These optional calls cost credits. The collector resumes from completed files. It records parsed predictions, prompt digests, usage and stop reasons. A provider can change serving behavior. The archived predictions fix the inputs to offline scoring.

```sh
python -m "$m.scale.independent" --collect /tmp/fresh-review --key-file "$KEY_FILE" > /tmp/fresh-predictions.json
python -m "$m.scale.independent" --large --collect /tmp/large-review --key-file "$KEY_FILE" > /tmp/large-predictions.json
```

The longer exploratory pass reuses the archived first pass and requests another prediction only for missing plans. Keep the original files intact. To collect that optional pass use the following command.

```sh
python -m "$m.scale.independent" --large --retry-missing --collect /tmp/second-review --key-file "$KEY_FILE" > /tmp/second-predictions.json
```

For offline scoring run the following commands. The first compares review, repair and the script alone. The second checks agreement only on additional predictions. It reports all three seeds of each one-pass arm.

```sh
python -m "$m.scale.external_retry"
python -m "$m.scale.fallback"
```
