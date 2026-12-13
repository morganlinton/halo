# Can Glimmer finish the code?

[Predict before probing](forecast/FINDINGS.md) tests whether Glimmer can derive the expected behavior, use tool output and finish the repair.

[When does Glimmer act on a failed example?](evidence/FINDINGS.md) compares six Halo runs and tests what happens when the request reverses.

[After the tests pass](recover/FINDINGS.md) compares Glimmer repairs across three training seeds and traces what happens when the agent sees a wrong result.

The reviewer study supplied a finished transcript. Here Glimmer controls the next action. It can replace a Python return expression, run checks or stop. A failed check returns the actual mismatch. Editing invalidates the earlier check. DONE ends the episode even if work remains.

## Pilot fixed before prediction

Compare original Glimmer with one seed 41 Halo LoRA adapter on the same 18 development episodes. Each of six pairs of new compound string transformations starts broken, partly repaired and already correct. The 12 broken or partial starts are the primary denominator. Report how many finish with correct code on visible and private examples, a passing check after the last edit and an explicit DONE. Also report code correctness alone, false DONE on incorrect code, unchecked DONE, timeouts and preservation on the six correct starts. Counts can overlap. Always stopping and never stopping must both fail.

Use the same prompt, greedy short decoding, 48 generated tokens per action and seven actions. The model sees current code, requirements and recent feedback. It never sees private test cases during inference. The evaluator interprets a narrow Python string expression grammar and can export the resulting source. There is no unrestricted shell. Correctness means passing these finite examples.

Halo trains on 198 next actions from 54 successful practice episodes. Practice uses single transformations. Development combines them and changes function names. The policy can learn the action format, copy fixes or use feedback. This pilot cannot isolate those effects. The starts share templates, the harness supplies a check status and the tasks fit in two short functions. Treat this as development evidence. Keep the earlier contest candidate until a stronger comparison replicates.

## Reproduce

From the repository root inside the pinned Halo image on one H200, choose fresh paths.

```sh
m=competition.glimmer_repair.claims.act
python -m $m.practice /tmp/practice
python -m $m.run /tmp/base.jsonl --generate
python -m competition.glimmer_repair.muse.train vanilla 41 /tmp/practice /tmp/trained
python -m $m.run /tmp/trained.jsonl --generate --adapter /tmp/trained/checkpoint-11
```

For offline scoring omit generation and the adapter. Add `--save /tmp/episodes` to export each final Python file and action history. The private Modal launcher uses the same modules. See the sibling completion study for the model and image pins.

## Additional check during the pilot

Before reading predictions, add an independent CPython replay. This leaves the primary score unchanged. Reconstruct only canonical expressions with the permitted methods and fixed function names. Import each resulting task.py in a fresh interpreter, check the original examples and compare against a separate specification on combinations of case, punctuation, Unicode and whitespace. Report broader correctness separately. This can expose accidental passes. Shared task definitions and short strings limit the check.

Run `python -m competition.glimmer_repair.claims.act.audit /path/to/actions.jsonl`. A failed check followed by a verified finish counts as recovery. Some agents may fix the code before checking it, so report this only among agents that observed a failure.

## Separate a learned habit from a runtime rule

A follow-up control is available with `python -m competition.glimmer_repair.claims.act.guard /tmp/guard.jsonl`. Add the same adapter option to test the trained model. If a model tries to stop without a current passing check, the runner spends that action on CHECK and returns the observation. The next action still belongs to the model. Attempts and interventions are logged separately. The runner cannot see the private tests and never grants extra turns.

Compare original and trained, each with and without this rule, on fresh problems. Count actual repairs, new breakage, abandoned attempts, premature stop requests and extra work. Blocking a claim earns no repair credit. The first pilot uses no intervention. An offline replay cannot tell us what a model would do after receiving different feedback.

## Fresh library and command test

A developer calls a library directly and also uses a command that calls the same library. The old command compensates for a missing library operation. Moving the fix into the library can apply it twice. For instance, stripping one leading v from vvrc must leave vrc. A simple example can pass while the command still drops both letters.

Six pairs share starting files. One request requires the command to preserve library output. Its twin requires an additional formatting operation. CHECK launches Python on both entry points with visible examples. Private cases exercise repeated prefixes, suffixes and other boundary conditions. The model can change both return expressions. It cannot edit tests or issue arbitrary shell commands.

Freeze the pilot weights, prompts, decoding and seven-action budget. Compare original and trained Glimmer, each alone and with the stop check. The primary score counts pairs where both variants end with a current passing check, DONE and correct private results. Also report individual correctness, attempted interventions, false stops, timeouts and token totals. A visible pass can still miss a private regression. No training or tuning on this panel.

Run `python -m competition.glimmer_repair.claims.act.compare /tmp/command-base.jsonl --generate` in the same image. Repeat with distinct paths and the three combinations of `--adapter /path/to/pilot` and `--guard`. Replay by dropping generation and adapter options, retaining the guard flag for guarded runs. Add `--save /tmp/repaired` to inspect both files per case.

Try the two-file failure locally with `python -m competition.glimmer_repair.claims.act.example /tmp/two-files`. This scripted demonstration writes starting, partial and finished Python files and executes the commands in each directory. It is separate from any model score.

For the original pilot, build the interactive replay with `python -m competition.glimmer_repair.claims.act.demo /path/to/results /tmp/repair.html`. The input folder must contain base.jsonl and trained.jsonl.

## Could a simple runner finish earlier?

After inspecting the original rollout, add a retrospective control. Replay the observed actions and silently run the visible examples after each changed edit. Return the first version that passes. If none passes, leave the task open. Private examples grade the selected version only. This control adds test executions, supplies no feedback and cannot predict how the model would react to new feedback. It measures whether a simple runner could recover correct work already present in the trajectory. Report invalid actions and unchanged edits separately. Run `python -m competition.glimmer_repair.claims.act.diagnose /path/to/actions.jsonl`.

## Replay the archived experiments

Read [the results and limitations](FINDINGS.md). From the repository root, run the commands below with Python 3.12. The first checks the practice digest and recorded results. The other two build standalone HTML walkthroughs. No model or GPU is needed.

```sh
m=competition.glimmer_repair.claims.act
r=competition/glimmer_repair/claims/act/results
python -m $m.verify --command
python -m $m.demo "$r" /tmp/pilot.html
python -m $m.command_demo "$r/command" /tmp/command.html
```

The retrospective diagnostic in `parity.py` checks agreement only when explicitly required. The new `retry.py` runner returns a disagreement as feedback and keeps the same seven-action limit. To run it in the pinned image use `python -m competition.glimmer_repair.claims.act.retry /tmp/fresh-retry.jsonl --adapter /path/to/pilot`. This intervention was designed on the command results. Use new problems for independent evaluation.
