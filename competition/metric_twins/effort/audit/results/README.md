# Routing audit results

[Protocol frozen before inference](../PROTOCOL.md) · [Job and source digest](job.json) · [CPU replay](../README.md)

The primary comparison uses the worked prompt on the new ten pairs, ordinary seed 41 against original Glimmer. The original quiz with added examples is retrospective. Repeat-fresh retrains ordinary seed 41. Every other named adapter uses its saved weights. Wrong means executable on all four logs but incorrect on at least one. Singles count questions correct on all four. See [all solved IDs and failure counts](report.json).

## Plain prompt on the routing quiz

| Analyst | Pairs /10 | Singles /20 | Runnable | Wrong |
|---|---:|---:|---:|---:|
| base | 2 | 10 | 17 | 7 |
| paired-41 | 6 | 14 | 20 | 6 |
| paired-42 | 4 | 12 | 20 | 8 |
| paired-43 | 3 | 11 | 18 | 7 |
| vanilla-41 | 5 | 13 | 19 | 6 |
| vanilla-42 | 4 | 11 | 18 | 7 |
| vanilla-43 | 5 | 13 | 20 | 7 |

Across training seeds 41–43, the number of pairs solved every time was vanilla 4, paired 2. On the original quiz this uses the original prompt.

## Worked prompt on the routing quiz

| Analyst | Pairs /10 | Singles /20 | Runnable | Wrong |
|---|---:|---:|---:|---:|
| base | 9 | 19 | 19 | 0 |
| paired-41 | 7 | 17 | 20 | 3 |
| paired-42 | 6 | 15 | 20 | 5 |
| paired-43 | 6 | 15 | 20 | 5 |
| vanilla-41 | 5 | 14 | 19 | 5 |
| vanilla-42 | 5 | 12 | 20 | 8 |
| vanilla-43 | 5 | 14 | 20 | 6 |

Across training seeds 41–43, the number of pairs solved every time was vanilla 5, paired 6. On the original quiz this uses the original prompt.

## Original quiz

| Analyst | Pairs /24 | Singles /48 | Runnable | Wrong |
|---|---:|---:|---:|---:|
| base | 4 | 19 | 43 | 24 |
| paired-41 | 18 | 42 | 48 | 6 |
| paired-42 | 18 | 42 | 48 | 6 |
| paired-43 | 20 | 44 | 48 | 4 |
| vanilla-41 | 14 | 36 | 48 | 12 |
| vanilla-42 | 18 | 42 | 48 | 6 |
| vanilla-43 | 18 | 42 | 48 | 6 |
| original-worked-base | 9 | 24 | 48 | 24 |
| original-worked-vanilla-41 | 12 | 32 | 47 | 15 |
| original-worked-paired-41 | 23 | 47 | 48 | 1 |
| repeat-base | 4 | 19 | 43 | 24 |
| repeat-fresh | 14 | 37 | 48 | 11 |

Across training seeds 41–43, the number of pairs solved every time was vanilla 14, paired 16. On the original quiz this uses the original prompt.

## What changes the winning setting?

All columns below use the original questions. Worked rows add the examples. The first block has 192 comparisons on the original logs. The second has 1,536 on simulated logs. Exact means the full winning set matches. Disjoint means neither set is empty and no winner overlaps. See [the category definitions](../README.md), [all original counts](decisions.json) and [the simulation breakdown](stress.json).

| Logs | Analyst | Exact | Disjoint | Unusable | Pairs correct on every log /24 |
|---|---|---:|---:|---:|---:|
| original | base | 117 | 10 | 36 | 4 |
| original | paired-41 | 183 | 8 | 0 | 18 |
| original | paired-42 | 180 | 6 | 0 | 18 |
| original | paired-43 | 186 | 6 | 0 | 20 |
| original | vanilla-41 | 177 | 8 | 0 | 14 |
| original | vanilla-42 | 183 | 6 | 0 | 18 |
| original | vanilla-43 | 181 | 6 | 0 | 18 |
| original | original-worked-base | 139 | 6 | 40 | 9 |
| original | original-worked-paired-41 | 190 | 2 | 0 | 23 |
| original | original-worked-vanilla-41 | 137 | 0 | 44 | 12 |
| original | repeat-fresh | 179 | 6 | 0 | 14 |
| simulated | base | 915 | 167 | 238 | 3 |
| simulated | paired-41 | 1426 | 66 | 0 | 18 |
| simulated | paired-42 | 1426 | 46 | 0 | 18 |
| simulated | paired-43 | 1490 | 46 | 0 | 20 |
| simulated | vanilla-41 | 1276 | 88 | 0 | 14 |
| simulated | vanilla-42 | 1430 | 46 | 0 | 18 |
| simulated | vanilla-43 | 1430 | 46 | 0 | 18 |
| simulated | original-worked-base | 1182 | 115 | 193 | 9 |
| simulated | original-worked-vanilla-41 | 1032 | 10 | 352 | 12 |
| simulated | original-worked-paired-41 | 1504 | 10 | 0 | 23 |
| simulated | repeat-fresh | 1293 | 74 | 0 | 14 |

## Interpretation

The prespecified routing comparison went against training. Given the same two worked examples, original Glimmer solved nine pairs and the selected ordinary adapter solved five. Original Glimmer made one invalid query and zero runnable errors. On the original grouped quiz, the worked prompt and twin seed 41 solved 23 pairs. That result also held across the additional simulated logs. The first job used one twin seed on the original worked prompt. The [follow-up](../COMPARISON.md) completes all seeds and adds shuffled controls. Keep the preselected ordinary adapter.

The [distinctions check](distinctions.json) is retrospective. It lists pairs where both queries ran and returned equivalent rows on all four routing logs even though the two reference answers differ somewhere. Under both prompts all six ordinary and twin adapters erased the distinction between bug tickets and calls on bug tickets. Five also erased the distinction between two signals on one call and two signals anywhere in the ticket history. A missing pair in this diagnostic can still contain errors. Original Glimmer had no such identical runnable pair.

Fresh Halo training solved 14 of 24 on the original quiz. Six predictions changed relative to the saved adapter and the new model solved 37 individual questions, up from 36. Base predictions matched byte for byte. The training state and weight digest here belong to the fresh run. The original adapter remains the release candidate.

## SQLite version difference in the exploratory stress replay

The original macOS report uses SQLite 3.53.1. In the pinned Linux image, SQLite 3.45.1 hits the unchanged query limit once more on the worked original answer to test-campaign-0-cost-0, simulated history 6. On macOS that execution returns wrong numbers but the right winners. On Linux it returns no usable result. We identified the extra limit by matching the fixture name and query hash across replays. This changes the exact winner count from 1,182 to 1,181 of 1,536 and unusable from 193 to 194. Correct table counts, disjoint rankings and all complete pairs stay unchanged. The main held-out comparison is unaffected.

Both [original](stress.json) and [Linux](stress-sqlite-3.45.1.json) reports are archived. The replay selects the exact expected report for SQLite 3.45.1 before comparing bytes. Other versions compare against the original and may fail if execution costs change. The resource limit and grading rule are identical.
