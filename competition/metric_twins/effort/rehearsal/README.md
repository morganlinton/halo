# Does the saved result reproduce?

Reloading the selected weights reproduced every original SQL prediction. Training again from the same recipe and seed changed four predictions and lost three pairs. The gain over base survived. Its size varied.

| One H200, seed 41 | Development pairs /16 | Questions /32 | ARC-Easy /32 |
|---|---:|---:|---:|
| Original Glimmer | 4 | 14 | 32 |
| Saved ordinary adapter | 14 | 30 | 32 |
| Fresh ordinary training | 11 | 27 | 32 |

Two newly wrong answers counted a shared call key instead of the issue. One used a nonexistent effort column. The fourth changed query still returned the right results. The [original training log](../results/training/vanilla-41/trainer_state.json) and [new log](trainer_state.json) agree on the first two logged losses and differ from step three. The rendered training hashes matched. The configs differ only in file locations. We have no established cause for the divergence. Keep the original selected checkpoint and report both runs.

The general check uses the first 32 ARC-Easy validation IDs sorted by SHA-256 of the ID, from [AI2 ARC](https://huggingface.co/datasets/allenai/ai2_arc/tree/210d026faf9955653af8916fad021475a3f00453). The Allen Institute for AI released this revision under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The saved probe keeps a subset of the IDs and answer labels and prefixes each ID with `arc-`. The source material retains its license. The stripped response must equal the answer label. All three runs reached the ceiling. This small check has limited power to detect broader regressions.

## Reproduce

The [job](job.json) used revision `e6fde1f6` in the [pinned Hopper image](../README.md). The source archive SHA-256 was `0b6e01b4fbf1f214850387106ac1f97c1e76345a83cd3906f74c1211a5092a84`. From the checkout root, supply the original selected adapter and a fresh output path. The script checks both selected files, rebuilds the corpus, trains once and scores all three models. Compare the generated prompt hash with [the report](report.json). No reserved inference runs here.

```bash
bash competition/metric_twins/effort/rehearse.sh /tmp/out /tmp/selected
```

The following offline command regenerates development fixtures, executes the archived SQL and grades the archived science responses against the stored labels. It checks every score against the job report. It does not download the science questions or validate their wording. Both macOS and native Linux reproduced the report.

```bash
python -m competition.metric_twins.effort.rehearse replay competition/metric_twins/effort/rehearsal
```
