# Does training help when every model has the calculator?

The [protocol](../MENU.md) uses the same 30 development pairs twice. Each wording changes the question while preserving the records and intent. The last column requires all four answers per pair. The choice of operation and the computed answer must both be correct.

| Calculator user | First wording /30 | Alternate /30 | Both /30 |
|---|---:|---:|---:|
| base | 18 | 13 | 12 |
| ordinary | 20 | 12 | 11 |
| contrast | 23 | 21 | 15 |

## Swapping the direct answers’ labels

Of 48 questions with a unique winner, the following counts require the correct decision before and after exchanging the two settings. The direct models received the guided prompt without answer examples.

| Direct model | Changed between A and B | Correct both ways |
|---|---:|---:|
| strong | 0 | 0 |
| ordinary | 5 | 4 |
| contrast | 3 | 3 |

The [scores](scores.json) include all operation confusions and failed pairs. The [retrieval baseline](retrieval.json) used only training text and the same calculator. With either corpus it solved 0 pairs on the first wording and 12 on the alternate wording. This diagnostic uses just one paraphrase per template. The repeated questions share wording, so the 30 pairs are dependent. The calculator uses a supplied parser for this particular record format.

## What survives both wordings?

All three additional robust wins over original Glimmer came from the same observational study template. The contrast adapter distinguished a historical rate from a rollout effect and requested study evidence. Original Glimmer and the ordinary adapter sometimes chose an effect calculation that the calculator refused. The contrast adapter still missed every workload-mix pair under the first wording and every missing-link pair under the alternate wording. One seed and repeated templates make this a lead for further research.

## How much do operation names matter?

The strict score requires an executable operation for the displayed input. In an exploratory [sensitivity analysis](sensitivity.json), we credited RUN, POOL and OBSERVED interchangeably when the intended operation was one of those three. This assumes a human can adapt the operation to the record format. Robust counts became 15, 12 and 23 for original, ordinary and contrast. Also treating observed and intervention rates as numerically interchangeable in randomized records gave 18, 15 and 26. Neither relaxation was available to the deployed calculator. These are hypothetical rescoring rules. Keep the original score.

Reproduce with `python -m competition.glimmer_repair.effort.choices.sensitivity competition/glimmer_repair/effort/choices/menu-results`.

## Next falsification test

Train a smaller menu with one rate operation and a separate evidence check. Balance which option wins and vary the order of labels. Hold training histories fixed when testing whether paired presentation helps. Freeze independently written cases where random assignment is insufficient because outcomes are missing, and cases where the study supports a comparison despite different wording. Include examples where asking for more information is wrong. Compare against the same tools and a worked prompt across multiple seeds. Keep the reserved quiz untouched until the parser supports its record format and the protocol is locked.
