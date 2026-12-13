# Can Glimmer catch its own bug after the tests pass?

Both agents edited a branch-name parser. Both saw a passing check. The ordinary adapter tried `origin/main` again and stopped. The recovery adapter tried `origin/origin/main`. Both entry points returned `origin/main`. The request required the command to return `main`, so the agent edited the command, checked it and stopped. Its files passed the private examples. Change the request and that same edit becomes a bug.

Replay `branch-0-1` with seed 41. This example illustrates a win. Every outcome, including regressions, appears below and in [the traces](results/).

## Practice after a passing check

Ordinary training finished 20 of 40 tasks in each run. Recovery training finished 32, 22 and 37. It met the [advance decision rule](README.md) in all three matched comparisons. Across repeated attempts it cut false completion claims from 60 to 29. Each seed saw the same 40 tasks, drawn from just ten related specifications.

The gain has a cost. On starts requiring a wrapper edit, recovery practice produced 50 verified finishes in 60 attempts. Ordinary practice produced zero. On starts where the wrapper already worked, recovery practice fell from 60 to 41. In seed 73 it changed ten working wrappers and also failed three library repairs on that slice. The agent still needs to learn when to leave code alone.

The earlier coding adapter made 19 false claims. Original Glimmer ran out of actions every time, sometimes repeating invalid edits. Its zero false claims come with zero verified finishes. The matched ordinary adapter is the more useful comparison because it learned the same action format.

Both new conditions use Halo supervised LoRA on the same pinned Glimmer, one H200, 216 examples and 12 updates. They have identical target actions in aggregate. Ordinary practice shows a failing check and probes after repair. Recovery practice puts a probe after a weak passing check. The full formatted inputs and targets total 81,174 and 80,838 tokens respectively. We changed feedback and action order together. The [protocol](README.md) gives the controls and commands. The initial study was frozen at `19226738`, the installation quiz at `95790cd8` and the exploratory runtime curriculum and quiz at `fee65d29`.

Recovered counts the full sequence of passing, exposing a mistake, repairing it, checking and finishing on the 20 starts needing another edit. Solved means the final files pass. Verified also requires a passing final check and DONE. Pairs count both requests verified out of 20. Near and transfer count verified finishes out of 24 familiar-operation and 16 unfamiliar-operation tasks. Keep counts verified finishes on the 20 starts needing no wrapper edit. Broader counts files passing additional Python examples. Hidden-output runs cannot demonstrate observed recovery. In the raw scores and manifest, caught and recovered on masked runs describe the sequence an outside observer can reconstruct. The model never saw those outputs.

| Model | recovered | solved | verified | pairs | false done | timeout | near | transfer | keep | broader |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base | 0 | 5 | 0 | 0 | 0 | 40 | 0 | 0 | 0 | 5 |
| previous | 0 | 20 | 20 | 0 | 19 | 1 | 12 | 8 | 20 | 20 |
| ordinary-41 | 0 | 20 | 20 | 0 | 20 | 0 | 12 | 8 | 20 | 20 |
| recovery-41 | 16 | 32 | 32 | 14 | 8 | 0 | 22 | 10 | 14 | 32 |
| ordinary-73 | 0 | 20 | 20 | 0 | 20 | 0 | 12 | 8 | 20 | 20 |
| recovery-73 | 9 | 22 | 22 | 5 | 18 | 0 | 13 | 9 | 7 | 22 |
| ordinary-107 | 0 | 20 | 20 | 0 | 20 | 0 | 12 | 8 | 20 | 20 |
| recovery-107 | 14 | 37 | 37 | 17 | 3 | 0 | 24 | 13 | 20 | 37 |
| recovery-41-blind | — | 21 | 21 | 1 | 19 | 0 | 12 | 9 | 20 | 21 |
| recovery-73-blind | — | 26 | 26 | 8 | 12 | 2 | 14 | 12 | 10 | 26 |
| recovery-107-blind | — | 28 | 28 | 10 | 12 | 0 | 18 | 10 | 10 | 28 |

Hiding probe results changed the action sequence on 20, 23 and 15 tasks. Verified finishes went from 32 to 21, 22 to 26 and 37 to 28. The model could infer the repair from the visible code. Withholding output also changes the prompt. The next test makes the code identical.

## Same code, different installation

A read-only dependency may already do the second transformation. The library starts correct. The request, files visible to the agent and ordinary passing examples match within each pair. Repairs and preserved count correct final code out of 12 each. Pairs require two verified finishes. Pairs after TRY additionally require the first difference between the two histories to be the observed probe result. This excludes pairs where actions diverged before observations did.

| Model | repairs | preserved | verified | pairs | pairs after try | false done | timeout | broader |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| base | 0 | 9 | 0 | 0 | 0 | 0 | 24 | 9 |
| previous | 0 | 12 | 11 | 0 | 0 | 11 | 2 | 12 |
| ordinary-41 | 0 | 12 | 12 | 0 | 0 | 11 | 1 | 12 |
| recovery-41 | 6 | 6 | 10 | 1 | 1 | 10 | 4 | 12 |
| ordinary-73 | 0 | 12 | 12 | 0 | 0 | 12 | 0 | 12 |
| recovery-73 | 8 | 2 | 9 | 0 | 0 | 14 | 0 | 10 |
| ordinary-107 | 0 | 12 | 10 | 0 | 0 | 10 | 4 | 12 |
| recovery-107 | 1 | 11 | 10 | 0 | 0 | 10 | 4 | 12 |
| recovery-41-blind | 0 | 12 | 12 | 0 | 0 | 12 | 0 | 12 |

Recovery verified both installations after a revealing probe on just one pair across three runs. Ordinary practice never solved both. A high single-task score can hide a strategy that always leaves the wrapper alone.

## Teach opposite decisions from the output

The runtime twins curriculum pairs identical histories up to the probe. The two results require opposite actions. In this fresh quiz the agent first has to fix the library, as in practice. The new arm used 94,043 formatted tokens, about 16% more than recovery, with the same 216 examples and 12 updates. Starting bugs, instructions and some probe strings also changed. This exploratory comparison cannot isolate pairing alone.

There are 32 tasks, 16 installation pairs, 16 starts needing a second repair and 16 needing the wrapper preserved. Transfer covers eight delimiter tasks. Masked rows have zero observable repairs by definition. All models see the same task prompts within each condition. Each receives at most seven actions and 48 generated tokens per action.

| Model | observed repairs | keep verified | solved | verified | pairs | pairs after try | false done | timeout | transfer verified |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 32 | 0 |
| feedback-107-blind | 0 | 16 | 16 | 16 | 0 | 0 | 16 | 0 | 4 |
| feedback-107 | 0 | 16 | 16 | 16 | 0 | 0 | 16 | 0 | 4 |
| feedback-41-blind | 0 | 6 | 14 | 14 | 0 | 0 | 18 | 0 | 2 |
| feedback-41 | 0 | 11 | 15 | 15 | 0 | 0 | 17 | 0 | 3 |
| feedback-73-blind | 0 | 16 | 16 | 16 | 0 | 0 | 16 | 0 | 4 |
| feedback-73 | 0 | 16 | 16 | 16 | 0 | 0 | 16 | 0 | 4 |
| ordinary-107 | 0 | 4 | 4 | 4 | 0 | 0 | 17 | 11 | 1 |
| ordinary-41 | 0 | 5 | 5 | 5 | 0 | 0 | 27 | 0 | 1 |
| ordinary-73 | 0 | 3 | 3 | 3 | 0 | 0 | 29 | 0 | 2 |
| recovery-107 | 0 | 5 | 14 | 5 | 0 | 0 | 8 | 19 | 1 |
| recovery-41 | 7 | 11 | 18 | 18 | 3 | 3 | 14 | 0 | 3 |
| recovery-73 | 4 | 0 | 13 | 13 | 0 | 0 | 19 | 0 | 4 |

The new training failed the key test. It verified both installations on zero pairs across three seeds. The earlier recovery method managed three pairs in seed 41 alone. The new method often stopped after the first edit.

A retrospective [audit](results/stop-audit.json) asks what happened after the first probe that contradicted the request following an edit and a passing check. The evaluator compares actual output with the private specification after the run. The agent sees the output and has to work out the expected answer itself.

| Runtime seed | Tasks showing a contradiction | Immediate DONE | Verified later |
|---|---:|---:|---:|
| 41 | 10 | 10 | 0 |
| 73 | 14 | 14 | 0 |
| 107 | 6 | 6 | 0 |

For example, on `ticket-0-0` both models in the walkthrough can run the program. The command should turn `bug/bug/patch` into `patch`. The runtime adapter sees `bug/patch` and stops. The earlier recovery adapter fixes it. These observations establish what reached the model. They do not establish that it recognized a mismatch internally.

## Remove the reminder

We specified these diagnostics at `8da54a97` before scoring the runtime quiz. The first repeats the same tasks without explicit advice to probe repeated markers. The tool descriptions, dependency contract and final check instruction remain. The second evaluates the new adapters on the already inspected installation quiz with its original prompt. These are sensitivity checks on existing tasks.

| Model | observed repairs | keep verified | solved | verified | pairs | pairs after try | false done | timeout | transfer verified |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 32 | 0 |
| feedback-107 | 0 | 16 | 16 | 16 | 0 | 0 | 16 | 0 | 4 |
| feedback-41 | 0 | 16 | 16 | 16 | 0 | 0 | 16 | 0 | 4 |
| feedback-73 | 0 | 16 | 16 | 16 | 0 | 0 | 16 | 0 | 4 |
| ordinary-107 | 0 | 0 | 4 | 0 | 0 | 0 | 18 | 14 | 0 |
| ordinary-41 | 0 | 2 | 2 | 2 | 0 | 0 | 30 | 0 | 0 |
| ordinary-73 | 0 | 6 | 6 | 6 | 0 | 0 | 26 | 0 | 2 |
| recovery-107 | 5 | 11 | 19 | 19 | 3 | 3 | 13 | 0 | 5 |
| recovery-41 | 5 | 15 | 21 | 21 | 5 | 5 | 11 | 0 | 5 |
| recovery-73 | 1 | 9 | 14 | 14 | 1 | 1 | 18 | 0 | 4 |

### Earlier installations with the new adapters

| Model | repairs | preserved | verified | pairs | pairs after try | false done | timeout |
|---|---:|---:|---:|---:|---:|---:|---:|
| feedback-107 | 0 | 12 | 12 | 0 | 0 | 12 | 0 |
| feedback-41 | 2 | 10 | 12 | 0 | 0 | 12 | 0 |
| feedback-73 | 0 | 12 | 12 | 0 | 0 | 12 | 0 |

Without the advice, the runtime models made 0, 32 and 0 probes, down from 32, 32 and 28. Each finished exactly the 16 tasks that needed no wrapper change. None solved both installations on the earlier quiz. The earlier recovery models sometimes improved without advice, reaching nine verified pairs after TRY across the three runs. Prompt sensitivity makes it risky to generalize from a single instruction.

## Ask for a prediction before showing the output

We froze this follow-up at `c3c25152` after discovering ignored contradictions. Four more prefix and suffix specifications give 16 tasks and eight pairs per seed. All arms use the same runtime adapter for that seed. Plain uses the usual prompt. Reminder adds comparison advice after the first probe. Predict adds a separate model call on the public requirement and chosen input before execution. It then supplies the raw prediction alongside the reminder. That extra call has up to 48 tokens. Valid means a two-string JSON array. Correct requires both strings to equal the requested behavior. No reference answer or automatic mismatch flag goes back to the model.

| Model | predictions | valid | correct | extra tokens | observed repairs | verified | pairs after try | false done | timeout |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain-41 | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 8 | 0 |
| reminder-41 | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 8 | 0 |
| predict-41 | 16 | 16 | 12 | 120 | 0 | 8 | 0 | 8 | 0 |
| plain-73 | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 8 | 0 |
| reminder-73 | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 8 | 0 |
| predict-73 | 16 | 16 | 0 | 168 | 0 | 8 | 0 | 8 | 0 |
| plain-107 | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 8 | 0 |
| reminder-107 | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 8 | 0 |
| predict-107 | 16 | 16 | 4 | 132 | 0 | 8 | 0 | 8 | 0 |

Plain, reminder and prediction each verified 8 of 16 tasks in every seed. None verified both installations in any pair. All 48 predictions were parseable. Only 16 matched the required outputs. In four of those cases the program disagreed with a correct prediction. Glimmer immediately stopped in all four. This small retrospective subset is recorded by case in the [audit](results/stop-audit.json).

Try `topic-0-0` in the prediction replay. Glimmer predicts that the command should print `fix`, sees `topic/fix` and stops. Asking for a prediction at inference time was insufficient here. Training on what action follows a disagreement remains untested.

## Scope and next experiment

The strongest supported claim is narrow. Practice after a misleading pass helped Glimmer repair more small programs when the relevant code was visible. Reliable decisions from runtime evidence remain unsolved. The tasks use a restricted Python grammar, short action histories and synthetic string transformations. They share scaffolding. We did not measure open-ended repository work, general reasoning regressions for these adapters or calibrated confidence. These are separate research results. The selected reviewer stays unchanged.

Next, train the agent to predict the required library and command outputs **before** running its chosen input. Then show its prediction beside the actual result and train it to identify the first disagreement, edit the responsible function and verify the repair. Include cases where both outputs already match. Compare against ordinary training and a prompt-only version at matched token and action budgets. Use new tasks where the distinguishing input is not a repeated string. Count prediction accuracy, ignored contradictions, verified pairs and unnecessary edits separately.

## Evidence

The [protocol and commands](README.md) regenerate practice and replay the traces. Each arm has raw actions, scores and independent Python checks. The interpreter restricts edits during inference. The verifier runs the reconstructed library and command in CPython on recorded checks, probe inputs and final grading inputs. It also compares broader examples against a separate regular-expression implementation. These checks validate the recorded executions within the tested inputs. They provide no proof for every possible string. All counts describe this specific model, prompt, action budget and task distribution.
