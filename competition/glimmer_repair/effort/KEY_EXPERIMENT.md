# Does practice with shared identifiers improve consistency?

## Decision rule fixed before inference

Use the same 16 development pairs, each asked two ways on identical logs. A robust pair needs both answers correct under both phrasings on all four fixtures. Compare the mean robust pair count across training seeds 41, 42 and 43, then the weakest seed. Also report the intersection across seeds, original accuracy, runnable errors and regressions. Retain the simpler recipe on a tie. Keep every run. These are repeated development measurements on two layouts. The final quiz stays sealed.

Compare ordinary and paired Halo training with the same 192 answers, one epoch, 11 optimizer steps and the existing greedy inference settings. Replace the last repository in each training layout with four new identity pairs. This keeps every old wording family, drops twelve repeated pairs and adds twelve new ones. Training uses 63,164 and 63,068 tokens respectively, about 2.4% fewer than before. Changes relative to the earlier experiment reflect the whole replacement, including the examples removed.

Rerun original Glimmer. Use archived predictions for the earlier six adapters on unchanged prompts. For a separate prompt experiment, run all thirteen models on the original questions with plain descriptions of the identifiers. Report this separately from the primary measure. Repeat the existing explicit cents check. Compare failures that count the shared verdict ID with those that choose the wrong cost basis.

## Inputs

From the repository root run `python -m competition.glimmer_repair.effort.key_mix /tmp/key-run` with the pinned Glimmer tokenizer available. The command checks the rendered files against key_mix.json. Only training conversations and development prompts go to the GPU. The earlier recipe, pinned revisions and image are in the [experiment guide](README.md).

## Reproduction

Run from the checkout root. For a CPU replay, use Python 3.12 on native Linux with libseccomp or on macOS. The HTML comparison opens offline. Each square shows the two questions and which answers missed.

```bash
D=$(mktemp -d)
R=competition/glimmer_repair/effort/key_results
python -m competition.glimmer_repair.effort.workflows "$D/dev" dev
python -m competition.glimmer_repair.effort.key_report "$D/dev" "$R/predictions" > "$D/report.json"
diff "$R/report.json" "$D/report.json"
python -m competition.glimmer_repair.effort.key_demo "$D/dev" "$D/report.json" "$D/consistency.html"
```

For a fresh training comparison on one H200 in the pinned Halo image, run `bash competition/glimmer_repair/effort/key_compare.sh /tmp/mt-keys`. This uses archived predictions for the previous adapters. To repeat their field-description check too, supply a second argument pointing to a directory containing the six earlier adapter folders named vanilla-41 through paired-43. The script checks their weight hashes. The actual job reloaded those six adapters and scored the predictions separately on a native Linux CPU.

## Exploratory follow-up

After seeing the first seed improve with field descriptions on the original wording, we specified a separate check. Append the identical descriptions to the alternate wording. Keep databases, adapters, decoding and reference answers unchanged. Count pairs that pass both phrasings with descriptions and compare with the original consistency score. Report gains and losses for every model. Keep the original comparison intact. This follow-up uses development data.

Replay the field check and add it to the interactive comparison using the same paths as above.

```bash
python -m competition.glimmer_repair.effort.field_check "$D/dev" --predictions "$R/fields" --report "$D/report.json" > "$D/fields.json"
diff "$R/fields.json" "$D/fields.json"
python -m competition.glimmer_repair.effort.key_demo "$D/dev" "$D/report.json" "$D/consistency.html" --fields "$D/fields.json"
```

To regenerate the follow-up predictions, export the prompts with `python -m competition.glimmer_repair.effort.field_check "$D/dev" --export "$D/fields.jsonl"`. Use the same Glimmer prediction command on each saved adapter and the original model, naming files as in the fields directory.
