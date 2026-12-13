# Hidden training did not reliably beat original Glimmer

Original Glimmer solved 9 of 48 workflows exactly. Removing the requested goal from training produced 8, 0 and 11. Reversing the candidate order in the second copy of each practice example produced 15, 21 and 5. The earlier adapters, trained with the goal visible, solved 5, 26 and 17. Every model took the same quiz with the goal hidden. See [all scores and paired comparisons](tables.md).

Neither new method passed the [advance rule](../README.md) fixed at d2b451e6. The order practice gain averaged 4.67 workflows over original Glimmer. Its descriptive bootstrap interval ran from −0.67 to +10.00. Only four workflows were exact in every order practice run. The original SQL candidate stays in place.

## A real tradeoff

Order practice reduced sensitivity to which event came first. Original Glimmer changed 70 of 192 field meanings when the candidates traded positions. The trained versions changed 34, 22 and 61. They also correctly classified more single-event fields in all three runs.

But original Glimmer recognized 52 of 64 unrelated fields. The order practice runs recognized only 26, 32 and 6. In this generator, an unrelated field contains every ID, so mistakenly accepting one can make an incomplete report look complete. The trained versions made 33, 35 and 39 such false completeness decisions overall, compared with 22 for original Glimmer. Each run had 96 incomplete reports. In 87 of those 107 errors, an unrelated source contributed missing IDs. Repeated reports share workflows.

The quiz measures synthetic descriptions with supplied candidate events. It reuses the earlier interface and roster generator, with new workflows and held-out descriptions. The earlier eight-workflow quiz was smaller and different. Comparing its raw totals with this quiz cannot isolate a change in the model.

## Try the replay

Start on **mocking**. ID 145 lacks a verdict about replacing the clock. All three order practice models accepted the availability of a mocking library as evidence of clock replacement in both candidate orders. Original Glimmer correctly identified the missing ID. Use the workflow filter to inspect gains as well as losses.

## Next experiment

Teach the difference between capability and observed use. Pair installed versus invoked tools, configured versus applied settings and suggested versus executed actions. Balance examples where neither candidate is supported. Vary how many IDs irrelevant fields cover so that a full roster does not signal irrelevance. Compare against original Glimmer and order practice on new workflows. Keep false completeness and exact accuracy as joint requirements.

The [job record](job.json) identifies the private H200 run. Each new adapter directory contains its configuration, trainer state and weight digest. Weights remain private. The earlier control metadata lives in the [event study](../../results/README.md).
