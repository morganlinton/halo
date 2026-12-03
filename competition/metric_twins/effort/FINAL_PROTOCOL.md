# Reserved comparison

This plan fixes the method and analysis before model inference on the reserved split. Use the generator, prompt builder, SQLite grader, predictor and [split hashes](seal.json) from revision `e6fde1f6`. Preserve the original logs, questions, contracts, prompt order and decoding. The reserved split has 24 pairs across two schema families. Do not tune on these results.

## Decisions from development

The candidate is the original ordinary adapter from seed 41. Ordinary training led on pairs correct under both development phrasings across seeds. We use the first scheduled seed even if another scores higher. Use the original schema prompt. The later field dictionary improved ordinary training and hurt the base on development. It changes the information supplied and remains exploratory. Exclude the later identifier curriculum from the reserved comparison.

## Measurements

- Compare the selected adapter with unmodified Glimmer on the same 48 single-turn questions. The primary result is the change in pairs correct out of 24. A pair passes only when both answers match on all four fixture variants. Report wins, losses, both correct and both incorrect.
- Separately compare ordinary and paired training for each matching seed (41, 42, 43). Use all six original adapters, verified against [training hashes](results/training/). Report every score, the three paired differences and their mean. Count the selected adapter once in this comparison. Report inconsistency if the sign changes.
- Use the pinned Hopper image on one H200, greedy decoding, batches of four and at most 256 generated tokens. Keep inference seed 41 for the matched comparison. Also repeat base and selected inference at seeds 42 and 43 for the organizer check. Report repeats individually. Greedy repeats do not increase the sample size.
- Report single-question accuracy, executable answers, executable errors, every failure category and pair counts by schema and metric. Count a clarification as a failure on these answerable questions. Keep the general science check separate.
- Preserve predictions and errors. Reject incomplete files. Resume only missing work after infrastructure failure with identical inputs and settings. If a scoring defect appears, preserve and disclose the original result and label any corrected analysis separately.

The observations share schemas, templates and fixtures. Give raw counts and descriptive differences. Avoid treating repeated seeds as independent questions. This experiment tests familiar metric distinctions in new layouts and words. It does not measure confidence calibration or the performance of real coding agents.
