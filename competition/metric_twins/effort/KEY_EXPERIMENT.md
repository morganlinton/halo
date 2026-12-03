# Does practice with shared identifiers improve consistency?

## Decision rule fixed before inference

Use the same 16 development pairs, each asked two ways on identical logs. A robust pair needs both answers correct under both phrasings on all four fixtures. Compare the mean robust pair count across training seeds 41, 42 and 43, then the weakest seed. Also report the intersection across seeds, original accuracy, runnable errors and regressions. Retain the simpler recipe on a tie. Keep every run. These are repeated development measurements on two layouts. The final quiz stays sealed.

Compare ordinary and paired Halo training with the same 192 answers, one epoch, 11 optimizer steps and the existing greedy inference settings. Replace the last repository in each training layout with four new identity pairs. This keeps every old wording family, drops twelve repeated pairs and adds twelve new ones. Training uses 63,164 and 63,068 tokens respectively, about 2.4% fewer than before. Changes relative to the earlier experiment reflect the whole replacement, including the examples removed.

Rerun original Glimmer. Use archived predictions for the earlier six adapters on unchanged prompts. For a separate prompt experiment, run all thirteen models on the original questions with plain descriptions of the identifiers. Report this separately from the primary measure. Repeat the existing explicit cents check. Compare failures that count the shared verdict ID with those that choose the wrong cost basis.

## Inputs

From the repository root run `python -m competition.metric_twins.effort.key_mix /tmp/key-run` with the pinned Glimmer tokenizer available. The command checks the rendered files against key_mix.json. Only training conversations and development prompts go to the GPU. The earlier recipe, pinned revisions and image are in the [experiment guide](README.md).
