# Matched comparisons

Each cell lists seeds 41, 42 and 43 in order. The same saved models appear throughout. All models see one question at a time. The original worked comparison expanded to the two remaining seeds after observing seed 41. See the [timeline](CONTROL.md), [control predictions](control/), [remaining worked predictions](repeat/) and [original audit](results/README.md).

| Quiz | Original | Ordinary | Twins | Shuffled |
|---|---:|---|---|---|
| Grouped, plain /24 | 4 | 14, 18, 18 | 18, 18, 20 | 15, 16, 20 |
| Grouped, worked /24 | 9 | 12, 24, 16 | 23, 22, 22 | 18, 20, 24 |
| Routing, plain /10 | 2 | 5, 4, 5 | 6, 4, 3 | 6, 4, 6 |
| Routing, worked /10 | 9 | 5, 5, 5 | 7, 6, 6 | 5, 5, 9 |

The routing comparison was fixed before the first job returned. The shuffled comparison was added while that job was running. These follow-ups reuse quizzes. No model was selected from them. The dashboard ranking and simulation reports retain the original audit arms.

To replay from the checkout root, use the audit replay script. The [control job](control/job.json) and [replication job](repeat/job.json) record the source commits and image. For live inference, the control and replicate modules take a new output folder and an optional `--adapters` directory containing the exact saved weights. See the [original training commands](../compare.sh) and [shuffled training commands](../decisions/run.sh).

## Which pairs survived every training seed?

| Quiz | Ordinary | Twins | Shuffled |
|---|---:|---:|---:|
| Grouped, plain /24 | 14 | 16 | 15 |
| Grouped, worked /24 | 9 | 21 | 18 |
| Routing, plain /10 | 4 | 2 | 3 |
| Routing, worked /10 | 5 | 6 | 5 |

The [intersection report](consistency.json) lists the IDs. Each cell counts the same pairs correct in all three runs. Original Glimmer has no training seed. Three runs are too few to estimate a reliable failure probability.

On grouped reports with examples, the gap between twins and ordinary training was twelve consistently solved pairs. Against shuffled training the gap was three. Twins lost to shuffled seed 43 on that quiz. On routing with examples, twins and shuffled training each solved 19 pairs in total across the three runs. The proposed requirement for a consistent matching advantage failed. One shuffled run tied original Glimmer. This leaves a narrower finding about the stability of grouped reports in these runs.
