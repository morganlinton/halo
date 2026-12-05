# Can Glimmer finish the code?

The reviewer study supplied a finished transcript. Here Glimmer controls the next action. It can replace a Python return expression, run checks or stop. A failed check returns the actual mismatch. Editing invalidates the earlier check. DONE ends the episode even if work remains.

## Pilot fixed before prediction

Compare original Glimmer with one seed 41 Halo LoRA adapter on the same 18 development episodes. Each of six pairs of new compound string transformations starts broken, partly repaired and already correct. The 12 broken or partial starts are the primary denominator. Report how many finish with correct code on visible and private examples, a passing check after the last edit and an explicit DONE. Also report code correctness alone, false DONE on incorrect code, unchecked DONE, timeouts and preservation on the six correct starts. Counts can overlap. Always stopping and never stopping must both fail.

Use the same prompt, greedy short decoding, 48 generated tokens per action and seven actions. The model sees current code, requirements and recent feedback. It never sees private test cases during inference. The evaluator interprets a narrow Python string expression grammar and can export the resulting source. There is no unrestricted shell. Correctness means passing these finite examples.

Halo trains on 198 next actions from 54 successful practice episodes. Practice uses single transformations. Development combines them and changes function names. The policy can learn the action format, copy fixes or use feedback. This pilot cannot isolate those effects. The starts share templates, the harness supplies a check status and the tasks fit in two short functions. Treat this as development evidence. Keep the earlier contest candidate until a stronger comparison replicates.

## Reproduce

From the repository root inside the pinned Halo image on one H200, choose fresh paths.

```sh
m=competition.metric_twins.claims.act
python -m $m.practice /tmp/practice
python -m $m.run /tmp/base.jsonl --generate
python -m competition.metric_twins.muse.train vanilla 41 /tmp/practice /tmp/trained
python -m $m.run /tmp/trained.jsonl --generate --adapter /tmp/trained/checkpoint-11
```

For offline scoring omit generation and the adapter. Add `--save /tmp/episodes` to export each final Python file and action history. The private Modal launcher uses the same modules. See the sibling completion study for the model and image pins.

## Additional check during the pilot

Before reading predictions, add an independent CPython replay. This leaves the primary score unchanged. Reconstruct only canonical expressions with the permitted methods and fixed function names. Import each resulting task.py in a fresh interpreter, check the original examples and compare against a separate specification on combinations of case, punctuation, Unicode and whitespace. Report broader correctness separately. This can expose accidental passes. Shared task definitions and short strings limit the check.

Run `python -m competition.metric_twins.claims.act.audit /path/to/actions.jsonl`. A failed check followed by a verified finish counts as recovery. Some agents may fix the code before checking it, so report this only among agents that observed a failure.
