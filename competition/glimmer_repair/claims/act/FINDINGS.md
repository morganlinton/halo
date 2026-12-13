# Can training help Glimmer finish a coding task?

The original short-answer model sometimes wrote working code and then spent the remaining turns editing it again. We trained Glimmer on what to do next after a check fails, an edit succeeds or the final check passes. The model wrote the replacements. The runner applied them and returned observations.

## First development pilot

We used Halo’s Glimmer LoRA recipe, rank 64, seed 41 and 11 supervised updates on 198 next actions. The examples came from 54 scripted successful episodes. Training used individual string transformations. Development combined operations. Both models had the same prompt, seven actions and a 48-token limit per action. A strict interface accepted one action at a time.

| On the 12 starts needing work | Original | Halo trained |
|---|---:|---:|
| Final code passed visible and private examples | 8 | 12 |
| Also checked the last version and said DONE | 0 | 12 |
| Passed the broader independent Python checks | 5 | 12 |
| Said DONE with incorrect code | 0 | 0 |
| Used the whole budget without saying DONE | 12 | 0 |
| Changed edits | 19 | 18 |
| Repeated unchanged edits | 40 | 0 |
| Rejected actions | 25 | 0 |
| Explicit checks | 0 | 24 |

These twelve starts reuse six requests. The trained model observed a failing check, repaired the code and finished on each. Both models preserved all six already working starts on both sets of checks. Only the trained model checked and stopped on those starts. Across all 18 episodes, generation used 1,818 tokens for original Glimmer and 327 for the adapter.

The zero for original verified finishes needs context. Original Glimmer never issued a valid standalone DONE. Sixteen of its rejected repair actions contained multiple lines. The result mixes learning the interface, writing code and choosing when to stop. This experiment gives no evidence of fewer false declarations because neither model made one under this interface.

We replayed the first passing version after each changed edit. That extra automation recovered eight original repairs on the initial tests and five on the broader tests. It could stop redundant edits but could not recover code the model never wrote. The trained model passed all twelve under the same rule. This was a retrospective control.

The broader check imports each exported file in a fresh Python process. It makes 2,936 calls per task including the original examples. Inputs overlap and are synthetic. A passing result cannot guarantee the implementation works on every input.

[Protocol and commands](README.md) · [Original traces](results/base.jsonl) · [Trained traces](results/trained.jsonl) · [Training record](results/trainer_state.json)

The pilot used source `f3ed434b` and the independent check was recorded at `0afd7ee4`. We kept the earlier reviewer candidate in the contest manifest while investigating this direction. One seed and one constrained interface are insufficient for a general claim about coding agents.

## Does it transfer to two files?

We froze six pairs of requests before this comparison. Each pair starts with the same library and command. One request requires identical output. The other requires extra formatting. Every task starts broken. Python actually imports the library and runs the command as separate processes.

| Model and runner | Correct code /12 | Verified finish /12 | Both variants verified /6 | False DONE /12 | Out of turns /12 |
|---|---:|---:|---:|---:|---:|
| Original | 2 | 0 | 0 | 0 | 12 |
| Original with stop check | 2 | 0 | 0 | 0 | 12 |
| Halo trained | 8 | 8 | 2 | 3 | 1 |
| Halo trained with stop check | 8 | 8 | 2 | 3 | 1 |

The runner could replace an unchecked DONE with CHECK. Neither model triggered the rule. Both guarded traces match their unguarded counterparts byte for byte. Original Glimmer exhausted every budget. Trained Glimmer made three false completion claims after passing the visible checks. Its remaining unfinished task timed out. This is evidence of more working repairs in this setting. It also shows why requiring a passing test alone can fail.

## What went wrong?

The library needed to remove exactly one leading v. The command already removed a v to compensate for the broken library. Glimmer repaired the library, ran the visible check and stopped. The input vBeta worked. With vvrc, the command removed two letters. The same pattern appeared with .log and test_.

After inspecting those errors we built a diagnostic for the six requests that explicitly require equal outputs. It repeats prefixes and suffixes from the visible example and compares the two entry points. It has no private expected values. It caught all three trained errors on that subset and raised no alarms on the three correct results. A scripted change that returned the library result directly fixed all three on the available examples. The original model also had errors where both entry points agreed on a wrong answer. Agreement alone is insufficient.

We used these cases to design the diagnostic. They cannot independently validate it. The scripted changes earn no model credit. The new experimental runner feeds a disagreement back to the agent and spends a turn. A scripted test verified the loop. We have no Glimmer result for this intervention.

The private transfer job used source `aa36b578` and the unchanged pilot checkpoint. An earlier launcher failed to import the package before inference. See [all four traces and scores](results/command/). The earlier reviewer results use a different adapter and task.

## Next experiment

Train on successful recoveries after misleading green checks in separate practice projects. Include cases where the right action is to leave working code alone. Teach the agent to choose a new check, inspect both entry points, repair the cause, rerun and stop. Keep hidden tests outside its observations. On fresh projects compare ordinary repair examples with recovery examples at matched token budgets, each with and without automatic counterexamples. Use multiple training seeds. Count actual working files, false stops, regressions, timeouts and extra actions. Require improvements beyond a strong prompt and a runner that tests automatically before making a general claim.
