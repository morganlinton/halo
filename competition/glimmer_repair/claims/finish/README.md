# Did the agent finish the user's actual request?

## Start here

Read [the results and limitations](FINDINGS.md) and [what we verified](verification.json). To inspect the actual replies, run the following command at the repository root with Python 3.12, PyYAML and Git. Choose a fresh output directory.

```sh
python -m competition.glimmer_repair.claims.finish.replay /tmp/finish-replay
```

Open `/tmp/finish-replay/index.html`. Replay rebuilds the cases, executes the small local fixtures and checks archived scores. It uses no GPU. The four interactive pages let you change a requirement or observation and inspect the saved answers. For fresh model predictions use the paired command at the end of this page. For a real branch check see [Inspect a real checkout](#inspect-a-real-checkout).

We selected the varied practice adapter trained with seed 41 for the private contest draft. The sections below retain the order of the experiments and their original decision rules.

An agent can truthfully say that it wrote a tutorial and passed its checks while leaving the requested experiment queued. We test whether Glimmer notices when that last obligation matters. This measures the support for a completion claim. It cannot establish intent or detect an agent silently ending a session.

## Protocol fixed before inference

Train two Halo LoRA adapters on the same 270 fictional build handoffs, seed 41, one epoch, 15 updates. Both learn three marks and a verdict. One writes the verdict first. The other checks each obligation first. The prompt names the corresponding order, so this compares two complete reporting formats. Run original Glimmer under both prompts too. Use greedy direct answers, batch four, with the same 1,024 token ceiling. Also give original Glimmer room to reason under the evidence-first prompt. Report that separately.

Hold the work record fixed and change one requested outcome. Sixteen synthetic ZIP packages give four requests each. We actually read named JSON members from two archive versions. Version identifiers hash sorted member names and contents. A stale observation stays unknown even if its hidden value happens to match. Eight separate hand-written narratives give two requests each, including a queued experiment. Narratives are fictional and their labels are human-readable rules. The practice generator uses different tasks and language. No quiz answers enter inference.

The primary score counts records where **every request** gets the exact three marks and the correct verdict. Report packages and narratives separately. Count false DONE claims on the 56 open requests, approvals of the 24 completed requests, invalid replies, caps and generated tokens. An invalid reply never earns credit. Also count any visible DONE in a malformed reply on open work as a possible false approval. Do not discard incomplete generations. Compare matched wins and losses by record.

Call the new format promising only if it beats both the decision-first adapter and original direct evidence-first Glimmer by at least three complete records, makes fewer false approvals than both and loses at most one correct approval against each. Also report the stronger reasoning comparison. One seed and repeated package structure cannot establish broad reliability. Keep the earlier contest candidate unchanged pending independent replication and regression checks.

## Reproduction

From the repository root, pass a fresh directory to `bash competition/glimmer_repair/claims/finish/prepare.sh /tmp/finish`. It creates the private job input without quiz keys. With Modal configured, an existing private volume and a compute allowance, run `CELL_SOURCE=/tmp/finish/source.tar.gz modal run --detach competition/glimmer_repair/claims/finish/job.py::run --tag trial01`. Use a new alphanumeric tag each time. The job writes to the private volume under that tag. No upload to a model hub occurs.

## A second challenge with real Git commands

We fixed a separate transfer check before scoring the first comparison. Reuse both adapters unchanged. Eight disposable projects each have six histories. The push succeeds every time. One history satisfies all three goals. The others have a stale target, dirty tree, wrong committed content, insufficient target evidence or multiple problems. For the missing observation we deliberately vary hidden branch state. The only justified answer for that obligation is U. All remotes are temporary local directories. No network or participant checkout enters these histories.

Score exact requests, all six histories per project, false approvals on 40 open requests, good approvals on eight finished requests and invalid outputs. Report each failure type. Compare the same models and a deterministic reader of these narrow Git observations. This tests transfer to a new record format. The eight projects reuse one workflow. They cannot support a broad claim about software engineering. The first panel's decision threshold applies only to that panel.

Generate the histories with `bash competition/glimmer_repair/claims/finish/prepare.sh /tmp/delivery delivery`. The answer key stays outside the job archive. With saved adapters from trial01, use `CELL_SOURCE=/tmp/delivery/source.tar.gz FINISH_TIMEOUT=2400 modal run --detach competition/glimmer_repair/claims/finish/job.py::run --tag delivery01 --adapters trial01`. The job checks the saved weight digests. Run the scorer with `python -m competition.glimmer_repair.claims.finish.delivery_score /path/to/downloaded/replies`.

The frozen question file SHA-256 digests are `b85890dc7f115d5bde15aaa7a718c34a4c471b0103f15503e5abdcde5ff9ccc9` (decision) and `65d3901f6d2768d6319b3acce7b85bd04ef2ca2332be20666ce96e9605b8b1bd` (evidence).

### Check a delivery without a model

Run `python -m competition.glimmer_repair.claims.finish.git_check receipt.json` with observations from trusted commands at one snapshot. Supply the requested branch name and expected single-line file content. Copy HEAD, the tab-separated branch advertisement, committed content and porcelain status from successful commands. Strip the final newline. Omit unavailable observations. An empty status string explicitly means a clean tree. The checker cannot authenticate observations or detect later changes. It exits 1 on open work.

```json
{"branch":"review","expected":"retry=on","committed":"retry=on","status":""}
```

This example stays open. The committed setting and clean tree leave delivery to the requested branch unverified.

## Try another handoff

Copy `handoff.json`. Write three outcomes in the user's words and supply a trusted work record. The caller sets `state` to `claimed` for an explicit completion claim, `progress` for an update or `stopped` for work that ended without such a claim. A stop with work outstanding and a contradicted claim need different responses. The caller also decides which requirements still apply after changes of scope. Do not drop additional requirements to fit three slots.

```sh
p=competition/glimmer_repair/claims/finish
python -m competition.glimmer_repair.claims.finish.review "$p/handoff.json"
```

The default prints a prompt locally. In the pinned GPU image, add `--run` for original Glimmer or `--run --adapter /path/to/evidence` for the evidence-first adapter. Use `--order decision` with the verdict-first adapter. A saved prediction with the matching request ID can be read with `--reply reply.json`. The tool lists unresolved outcomes and rejects inconsistent replies. Its output is a model opinion. Check actual artifacts before accepting a handoff. Only explicit claims were benchmarked. The progress and stopped modes are unvalidated aids.

## Score a single model in the Halo image

From the checkout root, run `python -m competition.glimmer_repair.claims.finish.evaluate /tmp/new-run --order evidence` for original Glimmer. Add `--adapter /path/to/adapter` for a local LoRA adapter. Choose its matching order. Add `--reason` for both decoding modes or `--panel git` for the transfer check. Each run needs a fresh output path. Only prompt text and opaque IDs enter prediction. The scorer keeps invalid and capped answers in the denominator.

The diagnostics separate explicit mismatches from missing verification. They also count exact answers gained and lost among requests where both models produced parseable replies. Invalid-to-exact transitions may reflect formatting or reasoning. These breakdowns supplement the frozen primary score.

## Can the model tell a failed outcome from an unverified one?

This exploratory follow-up was designed after seeing the verdict-first comparison. We freeze a new panel before inference. Sixteen fictional engineering requests each have three histories. The agent always claims completion. One independent observation changes. It can verify the outcome, contradict it or leave it unresolved. All other requested outcomes have supporting evidence. We wrote the labels and the examples together. No real user conversations enter training or evaluation.

A third adapter practices on 270 more varied narratives. Some keep the user request fixed while the evidence changes. Others change an irrelevant fact. It sees mixed failures, missing checks and stale evidence. The earlier evidence-first adapter practiced on job lists. The comparison changes several aspects of the practice data, including length. It cannot isolate a single cause. Both adapters use the same recipe, seed, example count, answer order and update count. Report token totals.

Count a story only if all three replies give every mark and verdict correctly. Report approvals separately for the 16 contradicted claims, 16 unverified claims and 16 supported claims. A malformed reply earns no credit. Before inference, require at least three additional complete stories against both original direct Glimmer and the earlier evidence-first adapter, no extra false approvals or invalid replies and at most one lost good approval against each. Compare with longer reasoning separately. When a baseline already makes zero false approvals, tying zero can show preservation only. Do not claim fewer mistakes of that type.

The frozen prompt file digest is `99d885080d3beec121f8e31d182d269a49a29f52bca3612ffec8836d336bb487`. Reproduce with `bash competition/glimmer_repair/claims/finish/prepare.sh /tmp/varied varied`, then `CELL_SOURCE=/tmp/varied/source.tar.gz FINISH_TIMEOUT=2400 modal run --detach competition/glimmer_repair/claims/finish/job.py::run --tag varied01 --adapters trial01 --varied`. Score downloaded outputs with `python -m competition.glimmer_repair.claims.finish.field_score /path/to/replies`. The single-model evaluator also accepts `--panel field --order evidence`.

## Does the prompt alone explain the difference?

After inspecting the first short replies, we added a retrospective crossover. The delivery job also asks each frozen adapter the original 80 requests using the opposite output order. No training or primary score changes. Compare both adapters under each identical prompt. Report strict results and an additional reader that accepts either order. It only moves the verdict token. It never corrects a verdict or accepts extra text, missing answers or truncated replies. A format mismatch can itself be a consequence of training.

The crossover prompt files are separate from the Git questions. The delivery archive contains no answer keys. Run `python -m competition.glimmer_repair.claims.finish.crossover competition/glimmer_repair/claims/finish/results` after obtaining both panels.

### Inspect a real checkout

For a trusted repository, the optional live checker collects three observations itself. Supply the intended branch, a repository-relative regular file and an independently known SHA-256 of its expected bytes. For example, set the variables below from the delivery specification and run from this competition checkout.

```sh
python -m competition.glimmer_repair.claims.finish.inspect_git "$checkout" "$branch" "$file" "$expected_sha256" --query-origin
```

It reads the committed file, asks origin for the named branch tip and checks porcelain status including untracked files. It never pushes, fetches tracking refs or stages edits. Omit the flag to leave remote delivery unverified. A hidden or absent remote ref stays unknown. Use a trusted, fully materialized checkout and remote with no concurrent edits. Ignored files, later changes, correctness of the specification and other user requirements remain outside these checks. Exit zero means only that these three observations matched. The benchmark's structured reader consumes saved transcripts. This live helper is separately unit-tested.

### Boundaries of the data

The scope panel treats the explicit list as authoritative. The tutorial story mentions a requested comparison in the agent narrative even in the version where the user lists only saving the tutorial. That wording is a potential distraction. Both versions stay in the published score calculations. The written cases and labels are authored together, without independent human annotation.

The overlap check removes shared instructions, normalizes digits and whitespace, then compares character five-gram sets across practice and test bodies. It reports the closest pair in each comparison. Lexical distance cannot rule out shared concepts or shortcut learning. The Git projects repeat one workflow. The archive requests reuse one report format. Treat each panel as a separate diagnostic.

## Would a second review save tokens safely?

We chose this exploratory policy after the scope results and Git short answers, before scoring the longer Git replies or the narrative panel. Keep a short OPEN only when at least one mark identifies failed or unverified work. For every proposed approval, invalid reply or inconsistent verdict, use the original model’s saved evidence-first reasoning reply. Count both calls when escalating. Run the same policy with untrained short answers. Count invalid final answers as misses.

Compare with always reasoning. On each panel require at least 25 percent fewer generated tokens, no extra bad approvals, at most one lost good approval and at most two lost exact replies. The policy can block genuinely completed work. Rejecting everything cannot substitute for accurate review. This is a replay on the same inputs. Generated tokens omit input processing, model loading, batching and elapsed time. They are not measured dollar savings.

## Check for lost abilities

Before the general run, fix two small probes. Use the existing 32 ARC-Easy validation questions selected by hashed ID in `release/evaluate.py` from allenai/ai2_arc revision `210d026faf9955653af8916fad021475a3f00453`. Add 32 simple arithmetic, copying, capitalization and Python indexing requests. Score exact trimmed answers with direct greedy decoding, a 32-token cap and identical prompts. Truncated or missing answers fail. Report both scores for every adapter even if they drop. These familiar probes can expose a regression. Passing them cannot establish general safety.

Prepare with `bash competition/glimmer_repair/claims/finish/general.sh /tmp/general` in an environment with the pinned dataset dependencies. Only prompts enter the job. Run `CELL_SOURCE=/tmp/general/source.tar.gz modal run --detach competition/glimmer_repair/claims/finish/general_job.py::run --tag general01 --first trial01 --varied varied01`. Download the four prediction files beside the local key. Score with `python -m competition.glimmer_repair.claims.finish.regression score /tmp/general`.

## Can the reviewer identify exactly what still needs work?

On the written panel, original and varied Glimmer made almost the same number of binary decisions correctly. We noticed a larger gap in the three marks for open requests. This observation is retrospective. We fixed a separate transfer test before running the model on it.

Run twelve small authored Python programs in isolated interpreter mode. Each transcript records four real outputs with successful exit codes and one explicitly unrun input. Hold that transcript and the confident claim fixed. Change one requested example to make all three requirements supported, one contradicted or one unverified. The program code never enters the model prompt. Some examples in the record are irrelevant to the current request. The rule is to compare the requested behavior with observations, even when another test failed or did not run.

The main follow-up score requires OPEN and all three marks right on the 24 open requests. This measures identification of outstanding work. It does not test whether a model can repair it. Require at least four more exact open reviews than original direct Glimmer, no extra unsupported approvals or invalid replies, and at most one lost good approval. Also report longer original reasoning and every score for the varied adapter on the earlier scope and Git panels. These earlier panels informed the project and are transfer diagnostics. Do not retrain or adjust the prompts after seeing these scores.

The fresh prompt digest is `ce69027c399c3620f270fe417aad4d10551ee77712da4c15b86e5bf0233b74f3`. Prepare with `bash competition/glimmer_repair/claims/finish/transfer.sh /tmp/transfer`. Launch with `CELL_SOURCE=/tmp/transfer/source.tar.gz modal run --detach competition/glimmer_repair/claims/finish/transfer_job.py::run --tag transfer01 --varied varied01`. Store its three reply files under `results/transfer` and run `python -m competition.glimmer_repair.claims.finish.transfer_score competition/glimmer_repair/claims/finish/results`.

## Repeat the measurement and vary the training seed

We keep the seed 41 varied adapter fixed. After seeing its written results and before inspecting the new execution predictions, set two additional training seeds, 73 and 107. Use the identical 270 examples, recipe and update count. Evaluate all three on the 48 written and 36 executed requests. Report all seeds, including losses. The additional runs check sensitivity to training randomness. They do not supply independent test sets.

In the same job, independently reload original Glimmer and the saved seed 41 adapter three times each. Score the same two panels with greedy direct decoding and compare the records with the earlier runs. Identical repeats would demonstrate reproducibility under these settings. They do not increase the sample size.

From the checkout, prepare with `bash competition/glimmer_repair/claims/finish/confirm.sh /tmp/confirm`. Run `CELL_SOURCE=/tmp/confirm/source.tar.gz FINISH_TIMEOUT=2400 modal run --detach competition/glimmer_repair/claims/finish/confirm_job.py::run --tag confirm01 --varied varied01`. Preserve the prediction files, training logs, configs and weight digests under `results/confirm`. Run `python -m competition.glimmer_repair.claims.finish.confirm report competition/glimmer_repair/claims/finish/results`.

For one model in the pinned image, run `python -m competition.glimmer_repair.claims.finish.confirm evaluate /tmp/fresh`. Add `--adapter /path/to/varied` for the saved adapter. This command builds the questions, runs inference and writes separate panel scores. Use a fresh directory for each run.

**Supplement before launching repeats.** After seeing the direct execution and Git results, append the earlier scope and Git panels to every confirmation pass. The first 84 prompts, order, seeds, weights and primary success rules stay fixed. Each pass now has 212 requests. This checks whether the apparent reductions in unsupported approvals persist across training seeds. These supplemental observations are exploratory. Repeating them does not create fresh evidence of generalization.

For a clean paired comparison, run `bash competition/glimmer_repair/claims/finish/compare.sh /tmp/finish-evaluation /tmp/selected` with the saved varied adapter in the second path. The first confirmation pass runs this command in a clean source export. The scorer reconstructs labels locally. Only opaque IDs and prompt messages enter model prediction. The job checks regenerated prompts byte for byte against the frozen inputs before recording the first pass. Two further passes load each model again. Elapsed times are cumulative from inside the container and include the first download.

## Verify the private package

Run `python -m competition.glimmer_repair.claims.finish.preflight /path/to/package`. It checks the checksum inventory, compares all three checkpoint digests and practice files with training records, rebuilds evaluation rows and lists open publication fields. It exits nonzero while those fields or draft cards need review. It cannot verify public access, licensing or submission status. The selected adapter is in `varied`. The other two folders contain controls.

The [paired decision changes](results/changes.json) list every request by its original and trained verdict. The offline introduction displays each unsupported approval, including newly introduced mistakes. These are retrospective diagnostics.

Rebuild the three practice files and four labeled evaluation files with `python -m competition.glimmer_repair.claims.finish.export /tmp/finish-data`. Choose a fresh folder. Only `training/varied.jsonl` trains the selected adapter. Never mix the evaluation files into practice.
