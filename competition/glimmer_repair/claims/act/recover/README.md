# What happens after a passing check?

[After the tests pass](FINDINGS.md) compares Glimmer repairs across three training seeds and traces what happens when the agent sees a wrong result.

Freeze this protocol before inference. The working hypothesis is that practice repairing errors after a misleading pass will help Glimmer discover and fix more such errors than ordinary practice on the same edits.

Every model gets seven actions, greedy direct decoding and 48 tokens per action. It can edit either Python return expression, run CHECK, choose an input with TRY or stop. TRY supplies actual outputs without a verdict. All models receive a strong hint to try repeated markers. No runner forces a probe or vetoes a stop. The engine interprets the restricted expressions. Private examples score the result and never enter the feedback.

## Comparison

Use original Glimmer, the earlier coding adapter and two new Halo LoRA conditions trained from the same pinned base. Use seeds 41, 73 and 107 for both conditions. Each sees the same 36 practice episodes and multiset of 216 next actions in 12 updates. Ordinary practice exposes the second bug in CHECK and probes the final result. Recovery practice uses a weaker CHECK and probes before deciding whether to edit again. Both practice leaving working behavior alone. The intervention changes the observations and action order together. Report actual input and target token totals.

Ten new specifications each have two starting wrappers and two requested behaviors. The library must transform the input once. The command should apply that transformation either once or twice in total. The ordinary examples cannot distinguish the two goals after the library is fixed. Six specifications use unfamiliar prefixes or suffixes. Four require collapsing adjacent delimiters, an operation absent from practice. These 40 related synthetic tasks share a scaffold.

## Decisions

Primary outcome on the 20 starts needing a wrapper change is observed recovery. The model must change code, get a passing CHECK, choose a TRY input exposing incorrect output on that version, subsequently edit to correct code, check the final version and stop with all private examples passing. A model that fixes the bug before a misleading pass deserves full working-code credit but cannot demonstrate this particular recovery behavior.

Report independently correct files, verified finishes, both variants verified per pair, false DONE, timeouts, informative probes, tokens and preservation on the 20 starts whose wrapper already has the right behavior. Report every seed separately. Call the method promising only if it beats matched practice on observed recovery and verified finishes in at least two seeds without increasing total false DONE across seeds. Report transfer separately. Never select a seed from these scores.

Finally suppress all TRY outputs for each recovery adapter while retaining its action history and CHECK feedback. This exploratory control tests whether outputs affect decisions. The withheld message changes the input distribution. If performance persists, the model may infer the fix from the code or follow a learned sequence. A trace alone cannot prove how it reached a decision. If time runs out, report missing runs.

## Additional test of dependence on feedback

Before inspecting the first comparison, freeze a separate installation test. Each pair presents identical code, request, ordinary examples and passing CHECK. An installed function whose implementation is hidden either does nothing or applies one more transformation. The library starts correct. The command needs two transformations in total. One twin needs repair and the other must stay working. The only information about the installed version comes from observed behavior. A sufficiently discriminating TRY can expose it. Repeating a delimiter just a few times may still be insufficient.

Use six fresh specifications with two starting wrappers each. Count whole pairs verified out of twelve, individual verified finishes, preservation, actual repairs, false claims and timeouts. Compare original, previous, matched ordinary seed 41 and recovery seed 41. Also suppress TRY observations for recovery seed 41. Freeze this seed regardless of the first scores. If the budget allows, add both other matched seeds. Hidden dependencies can also be probed by temporarily editing code and running CHECK. Inspect paired actions before attributing a difference to TRY. Masked runs are controls. Never count withheld evidence as a discovery. No model trains on this panel.

## Reproduction

Use the parent coding pilot’s pinned Glimmer revision and Halo image. Run from the checkout root. Generate practice locally, then train in the image. Repeat both arms at seeds 41, 73 and 107 with fresh paths. The adapter is under checkpoint-12.

```sh
m=competition.glimmer_repair.claims.act.recover
python -m "$m.practice" /tmp/practice
python -m competition.glimmer_repair.muse.train vanilla 41 /tmp/practice/recovery /tmp/new
python -m "$m.predict" /tmp/base.jsonl
python -m "$m.predict" /tmp/trained.jsonl --adapter /tmp/new/checkpoint-12
python -m "$m.predict" /tmp/blind.jsonl --adapter /tmp/new/checkpoint-12 --blind
python -m "$m.score" /tmp/trained.jsonl
```

The earlier coding pilot is a separate checkpoint. Use the same prediction command with its path. The private launchers expect the mounted checkpoints and a clean source archive. The installation runner takes a new output folder, the earlier pilot adapter and a folder containing the new adapters named by arm and seed. Its optional extra flag includes the remaining seeds. Only the installation implementation is hidden. The protocol tells every model that two possible versions exist.

The independent replay regenerates the lesson bytes, checks the training schedules, rebuilds actions and executes the reconstructed Python entry points on every recorded observation and final grading input. Identical executions are cached. A second specification uses regular expressions on additional combinations of case, punctuation, Unicode and whitespace. This broader check was added during the run before inspecting predictions. It leaves the primary score unchanged. Blind traces retain actual observations for auditing. The prompt builder masks those observations before the next model call. A probe that would expose an error in a blind trace does not establish that the model saw it.

## When only the output can tell you what to fix

The installation check starts with a working library. A second, exploratory study starts with a broken library and teaches the model to use runtime evidence. We designed it after seeing the first recovery run. Freeze its new quiz before inference. No training uses any quiz trace.

Each practice pair has identical code, request and ordinary test results through the first repair. The same extra input then produces different outputs. In one installation the correct next action is to stop. In the other it is to change the wrapper. Half the pairs start with a wrapper that already transforms its input. Some probes need three markers to expose an extra pass. Practice keeps the 216 targets matched by action type and exact edits. Probe strings, prompt lengths, starting bug and dependency context change, so this comparison tests the whole curriculum.

Use eight new specifications with four variants each. Compare original Glimmer, ordinary, recovery, runtime twins and runtime twins with probe outputs withheld. Run seeds in order 41, 73, 107 as the remaining credit cap permits. Report incomplete runs. The main question is how often both installations finish correctly after the first differing observation comes from TRY (16 pairs). Count actual repairs after a passing check on the 16 starts needing a wrapper change, verified finishes on the other 16, false completions and timeouts. Show the two new delimiter tasks separately. Compare matched seeds and the hidden-output control. Repeated seeds share the quiz. This is a small mechanism test on restricted Python edits.

Rebuild the archived scores and offline replays from the checkout root.

```sh
m=competition.glimmer_repair.claims.act.recover
python -m "$m.verify"
python -m "$m.verify" --installed
python -m "$m.feedback"
python -m "$m.demo" /tmp/repairs.html
python -m "$m.demo" /tmp/installations.html --installed
python -m "$m.demo" /tmp/feedback.html --feedback
```

For new runtime training in the pinned image, use an empty writable output directory and fresh temporary storage. Supply the earlier study directory with the original ordinary and recovery checkpoints. The previous pilot argument is unused in this mode. Match the seed count to the checkpoints being compared.

```sh
python -m "$m.feedback_train" /tmp/runtime 41 73 107
python -m "$m.install_run" /tmp/runtime /tmp/unused /tmp/study --feedback-seeds 3
```

## Do the agents need a reminder?

Before scoring the runtime quiz, we specified two exploratory replays using the frozen weights. First remove the explicit probe advice and the warning about a misleading pass. Keep the tool descriptions, last probe field, dependency contract, final CHECK requirement and every task fixed. Compare verified pairs after TRY, observed repairs and false claims against the same model with the hint. This measures sensitivity to those sentences. Second run the new adapters on the earlier installation quiz unchanged. That diagnostic starts with a correct library. We already saw the earlier models' scores on it. Neither replay adds independent tasks.

Pass `--reuse /tmp/runtime` to the installation runner instead of the training seed count to run both checks. Use a fresh output directory. Verify archived scores with `python -m competition.glimmer_repair.claims.act.recover.robustness`.

## Run the example yourself

From the checkout root, build the offline walkthrough with `python -m competition.glimmer_repair.claims.act.recover.showcase /tmp/after-pass` using a new output directory. Open its index.html or run the exported cli.py files directly. The page uses precomputed outputs. The files accept your own inputs.

The [findings](FINDINGS.md) include a retrospective count of ignored counterexamples. Recompute it with `python -m competition.glimmer_repair.claims.act.recover.stop_audit`. It uses the private specification only during scoring. The first wrong probe result after an edit and a passing check counts once per task. The audit excludes masked runs. It can establish what output reached the model. It cannot establish what the model understood.

## Predict the expected output before seeing the result

After inspecting ignored counterexamples, freeze four additional prefix and suffix tasks with four variants each. Use all three runtime adapters. Compare the original prompt, a reminder to compare outputs after the first TRY, and the same reminder plus the model's own prediction. The prediction gets one additional greedy call of up to 48 tokens. It sees the public request and chosen input before the probe executes. Its raw answer is shown even when malformed. The model receives no correctness signal from the evaluator. Score exact two-string JSON predictions separately. Compare verified pairs, false claims and observed repairs. These 16 related tasks are an exploratory diagnostic.

Run `python -m competition.glimmer_repair.claims.act.recover.expectation --generate /tmp/new-output /tmp/runtime` with an empty existing output directory. Omit the arguments to verify the archive.

## Verification

The [verification record](verification.json) identifies the tested revision. A clean private clone and the pinned Halo image passed 240 project tests and 11 subtests. The five rendered pages matched byte for byte. The upstream CPU conventions suite had the same 24 failures and 19 errors on the entry and its base. Those failures remain open.
