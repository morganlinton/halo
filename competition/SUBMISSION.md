# Metric Twins · Can a coding agent tell when it is done?

Meta post-training (`ft-meta`) on `meta-models/Muse-Glimmer-30B`. Team lead: @morganlinton

Two Python wrappers pass a weak public test. Either can still be wrong. We used Halo LoRA to teach Glimmer to predict the requested behavior before probing the installed helpers. It can edit, check and stop. A separate checker searches for a counterexample. Solving a pair requires correct finishes for both requests on all four installations.

**Prediction improved pair accuracy and failed the safety criterion.** Each seed saw the same 179 held-out pairs. Wrong finishes count individual installations.

| One pass | Ordinary pairs | Prediction pairs | Ordinary wrong | Prediction wrong |
| --- | ---: | ---: | ---: | ---: |
| 503 | 148 | 40 | 26 | 443 |
| 547 | 88 | 167 | 119 | 27 |
| 593 | 35 | 139 | 60 | 119 |
| Total | 271 | 346 | 205 | 589 |

Prediction gained 13.97 percentage points across 537 pair attempts and made 384 more wrong claims across 4,296 installations per arm. Our primary experiment added comparison labels. It lost to ordinary training after one pass. Two passes reversed that ranking as ordinary training deteriorated. Providers differed in that comparison.

**We kept the development choice**, prediction seed 503. It verified 686 finishes and timed out 303 times. Original Glimmer timed out throughout. Guided original with scripted actions solved 134 pairs. The selected adapter scored 30/32 on ARC-Easy against 32/32 originally.

**All 443 selected wrong finishes began with an incorrect prediction.** In retrospective replay, guided Glimmer and two agreeing adapters plus a scripted retry verified 865 finishes with zero wrong. They repaired 315 mistakes, withheld 136 previously correct finishes and solved 38 pairs. On 16 fresh pairs, requiring three predictions to agree cut wrong finishes from 9 to 0 and cost 11 verified finishes (107 to 96) with scripted repair. The full fresh agent run timed out. In a separate replay, DeepSeek and the script alone verified 1,212 of 1,432 with zero wrong. The trained writer added no demonstrated safety advantage.

Three H200 reruns matched both action logs exactly. The partial refit diverged at step three for an unresolved reason. Full retraining remains unverified. Mount the adapter and digest at `/tmp/selected` in the pinned Halo image.

```sh
bash competition/metric_twins/claims/act/forecast/scale/compare.sh /tmp/repair-eval /tmp/selected
```

[Judge rerun](metric_twins/claims/act/forecast/scale/RERUN.md) · [Review checklist](MORGAN_REVIEW.md) · [Results, sources and platforms](metric_twins/claims/act/forecast/DECEMBER.md). We reused Halo, Meta weights, ARC-Easy and Python references. Linkup informed 64 separate Python version pairs. The scripted teacher passed 512 cases. Glimmer has no score on them. Public links and branch await review.

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
