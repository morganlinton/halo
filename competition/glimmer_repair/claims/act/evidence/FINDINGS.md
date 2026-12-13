# When does Glimmer act on a failed example?

Give Glimmer a concrete expected output and teach it to mark which functions disagree before editing. Across three matched Halo runs, that change raised verified finishes from 177 to 188 of 192 attempts. False completion claims fell from 14 to 4. Remove the expected output and verified finishes fell from 131 with direct training to 117 with comparison training.

The unit is a ticket with four installations. The same 16 tickets recur at every seed. On the primary measure, getting every installation right, comparison won 16 to 14, 13 to 12 and 16 to 15. It met the [decision rule](README.md) frozen before scoring. These are repeated measurements on a small synthetic suite. Eleven extra finishes include nine on expansion, a single operation absent from practice. We have no estimate of improvement on ordinary repositories.

## One false finish

In ticket 01, installation 00, both functions receive `dbg9:dbg9:debug`. Each should remove one prefix. Both return the unchanged string. At seed 41 the directly trained model sees that output, runs the weak check, gets a pass and declares completion. The comparison model marks both wrong, fixes scan, runs the example again, fixes render and checks before stopping. Independent execution confirms the repair. This example illustrates the difference. Other seeds and failures are included below.

## Matched runs

Nebius generated the wording. Local code defined the behavior and verified each teaching trajectory. Both curricula contained 360 decisions and exactly 152,294 formatted tokens. Each checkpoint took 20 Halo updates on one H200. The comparison targets and subsequent histories include two flags in place of a neutral prefix. The experiment cannot separate predicting the flags from reading them later.

A verified finish needs correct behavior, a passing final check requested by the agent and a stop. False DONE counts stops with incorrect code. Correct code without a final check earns neither label. Timeouts also fail. Original Glimmer and the prior checkpoint struggled with this interface, so direct training is the useful comparison.

### Expected and observed output visible



| Model | All four /16 | Verified /64 | False DONE | Timeout | Working starts /16 | Expansion /16 |
|---|---:|---:|---:|---:|---:|---:|
| base | 0 | 0 | 4 | 44 | 0 | 0 |
| previous | 0 | 1 | 6 | 42 | 1 | 1 |
| direct-41 | 14 | 62 | 2 | 0 | 16 | 15 |
| compare-41 | 16 | 64 | 0 | 0 | 16 | 16 |
| direct-73 | 12 | 52 | 12 | 0 | 16 | 4 |
| compare-73 | 13 | 60 | 4 | 0 | 16 | 12 |
| direct-107 | 15 | 63 | 0 | 1 | 16 | 16 |
| compare-107 | 16 | 64 | 0 | 0 | 16 | 16 |

### Observed output hidden

| Model | All four /16 | Verified /64 | False DONE | Timeout | Working starts /16 | Expansion /16 |
|---|---:|---:|---:|---:|---:|---:|
| direct-41 | 0 | 16 | 48 | 0 | 0 | 4 |
| compare-41 | 0 | 16 | 48 | 0 | 0 | 4 |
| direct-73 | 0 | 0 | 0 | 64 | 0 | 0 |
| compare-73 | 0 | 15 | 49 | 0 | 0 | 3 |
| direct-107 | 0 | 15 | 45 | 4 | 0 | 4 |
| compare-107 | 0 | 13 | 49 | 0 | 0 | 4 |

### Expected output omitted, written requirement retained

| Model | All four /16 | Verified /64 | False DONE | Timeout | Working starts /16 | Expansion /16 |
|---|---:|---:|---:|---:|---:|---:|
| direct-41 | 8 | 51 | 7 | 6 | 15 | 8 |
| compare-41 | 2 | 27 | 15 | 22 | 2 | 5 |
| direct-73 | 5 | 36 | 18 | 8 | 8 | 1 |
| compare-73 | 2 | 37 | 18 | 9 | 10 | 4 |
| direct-107 | 3 | 44 | 14 | 6 | 7 | 6 |
| compare-107 | 8 | 53 | 5 | 6 | 14 | 12 |

## Does the model just edit whichever tool returned the input?

The reversal quiz makes that shortcut useless. Both tools change the input. For the same installed code and observed strings, reversing the requested delimiter flips which tools need repair. A blanket edit can still pass every functional check. The targeted count requires a verified finish in both directions and edits to exactly the tools that needed them. A pair is one installation tested in both directions. An entire context covers four such pairs.

With the worked answer, direct training verified both directions and targeted the right tools in 93 of 96 repeated pairs. Comparison training did so in 91. Both methods can respond to the changed request. The extra flags gave no consistent advantage here.

### Reversal with the expected output

| Model | Verified /64 | False DONE | Timeout | Both /32 | Both targeted /32 | All eight /8 | All eight targeted /8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| base | 0 | 0 | 48 | 0 | 0 | 0 | 0 |
| compare-107 | 64 | 0 | 0 | 32 | 32 | 8 | 8 |
| compare-41 | 64 | 0 | 0 | 32 | 32 | 8 | 8 |
| compare-73 | 60 | 0 | 4 | 28 | 27 | 4 | 3 |
| direct-107 | 64 | 0 | 0 | 32 | 32 | 8 | 8 |
| direct-41 | 64 | 0 | 0 | 32 | 32 | 8 | 8 |
| direct-73 | 61 | 0 | 3 | 29 | 29 | 7 | 7 |

### Exploratory repeat without the expected output

| Model | Verified /64 | False DONE | Timeout | Both /32 | Both targeted /32 | All eight /8 | All eight targeted /8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| base | 0 | 0 | 60 | 0 | 0 | 0 | 0 |
| compare-107 | 64 | 0 | 0 | 32 | 31 | 8 | 7 |
| compare-41 | 64 | 0 | 0 | 32 | 32 | 8 | 8 |
| compare-73 | 62 | 0 | 2 | 30 | 23 | 6 | 2 |
| direct-107 | 64 | 0 | 0 | 32 | 23 | 8 | 4 |
| direct-41 | 64 | 0 | 0 | 32 | 32 | 8 | 8 |
| direct-73 | 61 | 0 | 3 | 29 | 27 | 7 | 6 |

Without the worked answer, the strict counts were 82 for direct training and 86 for comparison. Seed 107 explains the lead. At that seed both verified every task, but direct training touched unnecessary tools more often. Seed 73 went the other way. We ran this repeat after inspecting the first reversal scores. It adds no independent tickets.

## What to take forward

A developer can give a coding agent one failing input and its intended output, then ask it to identify the mismatching functions before editing. That helped in the first controlled study. A blanket claim that the flags improve autonomous coding would exceed the evidence. The reversal task covers one idempotent operation. The first quiz reuses three operation families from training. All tasks use the same constrained action language and a seven-action limit. None tests repository navigation, arbitrary patches or general reasoning regressions.

The next experiment should hold out entire operations and mix practice with and without worked examples. Require the agent to predict the expected output from the written requirement before probing. Score that prediction separately from selecting the right tool and completing the repair. Use new tasks and keep these quizzes as diagnostics.

## Audit trail

The primary design was frozen at a3a20c41. The reversal design was frozen at 3fc4395a after an early primary result. The repeat was specified at 1580ca59. All comparisons used the same six adapter files. The private Modal jobs were evidence02, challenge01 and infer01. The earlier evidence01 launch failed before training. The pinned model, image and commands are in the [protocol](README.md). The results directory contains every action, observation, score, adapter digest and training record. The first-probe analysis is descriptive. The two offline viewers replay saved decisions. No new model was selected for publication.

The [verification record](verification.json) covers the measured revision. A clean clone reproduced all 2,176 episodes and both viewers. Ruff passed. All 250 project tests and 11 subtests passed locally and in the pinned Halo image. The wider Halo conventions suite reported 24 failures and 19 errors. The same test names failed or errored at the manifest base.
