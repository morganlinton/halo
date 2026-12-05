# Can practice separate one event from a whole history?

Frozen pilot. Replace 12 of the original 96 pairs with the 12 practice pairs from 93079550. Replace the same group positions as the earlier column experiment. Keep the original shuffle seed and Halo Glimmer recipe. Train ordinary and paired LoRA adapters from the pinned base at seeds 41 and 42. Verify all original adapter hashes. Score original Glimmer and the matched old and new adapters with identical greedy decoding, 256 tokens per question. Report every arm. Two seeds give a pilot estimate.

The primary measure is complete pairs out of six on the separate scope quiz. Both questions must match on all four databases. Compare new against old within each method and seed. Check the original failure separately on the alignment pair from the transfer probe. Report the other nine transfer pairs as a regression check, using the same 48 independent databases. These ten pairs are now development evidence. Keep the contest candidate and final quiz unchanged.

Call a method promising only if both seeds improve on the six pairs, both solve the original alignment pair, and neither loses total correct pairs on the other nine. Report individual gains and losses too. Training changes the composition of the data, so any differences include the effect of removing old examples. The narrow quiz has only three schema families.

Run in the pinned Halo image with a new output path and the six original adapter directories. Score locally on macOS or Linux with libseccomp.

```bash
bash competition/metric_twins/effort/audit/witness/scope_run.sh /tmp/scope-run /tmp/adapters
python -m competition.metric_twins.effort.audit.witness.scope_report /tmp/scope-run
```
