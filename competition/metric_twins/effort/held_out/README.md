# Held-out coding workflow results

The [plan](../FINAL_PROTOCOL.md) selected ordinary training, seed 41, before inference. Original Glimmer solved 4 of 24 pairs. The selected adapter solved 14. It gained ten and lost none. Runnable but wrong answers fell from 24 to 12 of 48 questions. The model received a schema and one question at a time. Each pair required both answers on all four logs.

## Every run

| Model | Pairs /24 | Singles /48 | Runnable /48 | Ran but wrong | Retry /6 | Review /6 | Cost /6 | Rate /6 | Campaign /12 | Dispatch /12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base | 4 | 19 | 43 | 24 | 2 | 1 | 1 | 0 | 0 | 4 |
| vanilla-41 | 14 | 36 | 48 | 12 | 4 | 6 | 2 | 2 | 7 | 7 |
| paired-41 | 18 | 42 | 48 | 6 | 4 | 6 | 2 | 6 | 9 | 9 |
| vanilla-42 | 18 | 42 | 48 | 6 | 6 | 6 | 2 | 4 | 8 | 10 |
| paired-42 | 18 | 42 | 48 | 6 | 6 | 6 | 2 | 4 | 8 | 10 |
| vanilla-43 | 18 | 42 | 48 | 6 | 6 | 6 | 2 | 4 | 8 | 10 |
| paired-43 | 20 | 44 | 48 | 4 | 6 | 6 | 2 | 6 | 10 | 10 |
| base-repeat-42 | 4 | 19 | 43 | 24 | 2 | 1 | 1 | 0 | 0 | 4 |
| vanilla-41-repeat-42 | 14 | 36 | 48 | 12 | 4 | 6 | 2 | 2 | 7 | 7 |
| base-repeat-43 | 4 | 19 | 43 | 24 | 2 | 1 | 1 | 0 | 0 | 4 |
| vanilla-41-repeat-43 | 14 | 36 | 48 | 12 | 4 | 6 | 2 | 2 | 7 | 7 |

Vanilla means ordinary training. Paired means twins. The first seven rows use inference seed 41. Repeat rows change only the greedy inference seed. Training seeds and inference repeats answer different questions. The repeats add no independent questions. See [all failures and paired differences](report.json) and [consistency across seeds](consistency.json).

## How much did the extra logs catch?

This descriptive check reuses the same predictions. The simple fixture deliberately lets two definitions agree. The explorer marks a pair with an exclamation point when it passes on that fixture and fails on another.

| Analyst | Simple log alone /24 | All four logs /24 | Apparent passes lost |
|---|---:|---:|---:|
| Original | 14 | 4 | 10 |
| Ordinary 41 | 18 | 14 | 4 |
| Twins 41 | 22 | 18 | 4 |
| Ordinary 42 | 22 | 18 | 4 |
| Twins 42 | 24 | 18 | 6 |
| Ordinary 43 | 24 | 18 | 6 |
| Twins 43 | 24 | 20 | 4 |

These gaps describe deliberately constructed logs. They cannot estimate how frequently production dashboards are wrong. We measure runnable wrong answers directly. We did not collect a model confidence score.

## Where pairing helped

Ordinary training solved 50 of 72 repeated pair opportunities. Twins solved 56. That is an average gain of two pairs per seed, or 8.3 percentage points. The 72 opportunities reuse the same 24 pairs. Across matched seeds, twins gained four pairs, tied and gained two. No previously solved pair was lost in those comparisons. Every gain involved pass rates. This topic breakdown is descriptive. Twins solved 16 of the same pairs across all seeds, versus 14 for ordinary training. Four cost pairs defeated all six adapters. The earlier [development comparison](../results/README.md) favored ordinary training. These results cover only two held-out layouts and related wording forms. They do not establish a general advantage for pairing.

The highest individual score was 20. We retain the preselected adapter. Picking a different model after this evaluation would require a fresh independent test. The [training rehearsal](../rehearsal/README.md) also shows variation when retraining with the same seed.

## Rebuild the evidence

The [job](job.json) used one H200, the pinned Hopper image and code at bbd4ef70. The source archive SHA-256 was 55bec164bb18a335960f36f89fcba32ec77f7315cfcd0fb758ee14c9e3c0273d. The job checked all six adapter hashes before inference. The following offline commands regenerate the fixtures, verify every score and build the [walkthrough](../WALKTHROUGH.md). Use Python 3.12 on macOS or Linux with libseccomp. Run from the repository root in Bash.

```bash
d=competition/metric_twins/effort/held_out
python -m competition.metric_twins.effort.evidence "$d" > /tmp/consistency.json
diff "$d/consistency.json" /tmp/consistency.json
python -m competition.metric_twins.effort.workflows /tmp/held-out test
python -m competition.metric_twins.effort.replay --split test /tmp/held-out /tmp/Metric-Twins.html "$d"/{base,vanilla-41,paired-41,vanilla-42,paired-42,vanilla-43,paired-43}.jsonl
```

## Clean scoring replay

A separate [verification job](verification.json) ran the original three-seed `score_selected.sh` command on one H200 using the evaluator and template from a fresh clone at `1c2415d1`. We supplied the original adapter locally. Each of the six files matched the corresponding archived predictions byte for byte. The job ran for 773 seconds including setup. The manifest rounds that time up to 13 minutes. This checks inference with the saved weights. The current manifest wraps the same script with file retrieval, digest checks and a JSON summary. The new wrapper was tested with a local HTTP fixture and archived predictions on CPU. Cold Hub and GPU time for this interface remain unmeasured. The separate training rehearsal above measures variation from retraining.

The entry adds its own evaluator. A bare upstream checkout lacks that command. The Halo library, training entry points, Glimmer recipe and chat templates match the pinned upstream revision. Use the entry checkout to score both original Glimmer and the adapter.
