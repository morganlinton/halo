# Can practice separate one event from a whole history?

Frozen pilot. Replace 12 of the original 96 pairs with the 12 practice pairs from 93079550. Replace the same group positions as the earlier column experiment. Keep the original shuffle seed and Halo Glimmer recipe. Train ordinary and paired LoRA adapters from the pinned base at seeds 41 and 42. Verify all original adapter hashes. Score original Glimmer and the matched old and new adapters with identical greedy decoding, 256 tokens per question. Report every arm. Two seeds give a pilot estimate.

The primary measure is complete pairs out of six on the separate scope quiz. Both questions must match on all four databases. Compare new against old within each method and seed. Check the original failure separately on the alignment pair from the transfer probe. Report the other nine transfer pairs as a regression check, using the same 48 independent databases. These ten pairs are now development evidence. Keep the contest candidate and final quiz unchanged.

Call a method promising only if both seeds improve on the six pairs, both solve the original alignment pair, and neither loses total correct pairs on the other nine. Report individual gains and losses too. Training changes the composition of the data, so any differences include the effect of removing old examples. The narrow quiz has only three schema families.

Run in the pinned Halo image with a new output path and the six original adapter directories. Score locally on macOS or Linux with libseccomp.

```bash
bash competition/glimmer_repair/effort/audit/witness/scope_run.sh /tmp/scope-run /tmp/adapters
python -m competition.glimmer_repair.effort.audit.witness.scope_report /tmp/scope-run
```

## Could more practice fix the shared error?

I replaced 12 training pairs with examples about evidence on one event versus evidence across a history. Both training methods improved from zero to three complete pairs out of six at both seeds. That tied the original model. Only ordinary training at seed 41 also solved the earlier alignment pair. Neither method met the rule I set before training. I kept the original contest adapter.

One wording deserves caution. I used “the two flags coincide” to mean both flags were present on the same event. A reader could interpret that as equal values, including two zeros. The new ordinary seed 41 adapter did exactly that. I retained the original scores. A follow-up should explicitly say both flags are set.

| Model | Scope questions / 12 | Scope pairs / 6 | Original distinction / 1 | Other pairs / 9 |
|---|---:|---:|---:|---:|
| base | 9 | 3 | 0 | 1 |
| old-vanilla-41 | 3 | 0 | 0 | 6 |
| new-vanilla-41 | 9 | 3 | 1 | 8 |
| old-paired-41 | 3 | 0 | 0 | 6 |
| new-paired-41 | 9 | 3 | 0 | 5 |
| old-vanilla-42 | 3 | 0 | 0 | 5 |
| new-vanilla-42 | 9 | 3 | 0 | 8 |
| old-paired-42 | 3 | 0 | 0 | 7 |
| new-paired-42 | 9 | 3 | 0 | 7 |

The [archive](scope_results/) holds every prediction, the training token counts and the full score breakdown. The comparison was frozen at 7dd461e4. Replay with the command below.

```bash
d=competition/glimmer_repair/effort/audit/witness/scope_results
python -m competition.glimmer_repair.effort.audit.witness.scope_report "$d" | diff "$d/report.json" -
```
