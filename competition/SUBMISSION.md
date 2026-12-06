# Metric Twins · Can a coding agent tell when it is done?

Meta post-training (`ft-meta`) on `meta-models/Muse-Glimmer-30B`. Team lead: @morganlinton

**How often does an agent say “done” on a broken repair?** On the same 1,432 installations, guided review and one scripted retry cut wrong finishes from 443 to 39. This retrospective result depends on extra work at inference. Training alone failed the safety test below.

Two Python wrappers can pass a weak test and still be wrong. We used Halo LoRA to teach Glimmer to predict the requested behavior before probing, editing and checking its work. A separate checker searches for counterexamples. A whole pair requires verified finishes for both requests on all four installations.

**Prediction failed our safety criterion.** We required no increase in wrong finishes. Each seed saw the same 179 held-out pairs.

| One pass | Ordinary pairs | Prediction pairs | Ordinary wrong | Prediction wrong |
| --- | ---: | ---: | ---: | ---: |
| 503 | 148 | 40 | 26 | 443 |
| 547 | 88 | 167 | 119 | 27 |
| 593 | 35 | 139 | 60 | 119 |
| Total | 271 | 346 | 205 | 589 |

Prediction gained 13.97 percentage points across 537 pair attempts but made 384 more wrong claims across 4,296 installations per arm. Our primary experiment added comparison labels and solved 144/537 after one pass. Two passes reversed that ranking as ordinary training deteriorated. The two-pass arms used different providers.

**We kept development seed 503 at 40/179.** Original Glimmer timed out throughout. Guided original with scripted actions solved 134 pairs. ARC-Easy fell from 32/32 to 30/32. All 443 wrong finishes from the selected writer began with an incorrect prediction.

| Retrospective policy, 1,432 installations | Verified | Wrong | Unresolved |
| --- | ---: | ---: | ---: |
| Selected writer | 686 | 443 | 303 |
| Guided review alone | 651 | 0 | 781 |
| Guided review and scripted retry | 1008 | 39 | 385 |
| Require at least one of two other adapters to agree | 1004 | 1 | 427 |
| Require both to agree | 865 | 0 | 567 |
| DeepSeek review and retry | 984 | 0 | 448 |
| DeepSeek and script alone | 1212 | 0 | 220 |

Review alone withheld every wrong claim here. Retrying fixed 357 wrong repairs but broke 3 correct ones. DeepSeek with the script alone outperformed the reviewed writer. Unresolved includes withheld claims and timeouts. The middle threshold was exploratory. Requiring both votes withheld one more wrong finish and 139 more correct ones.

On 16 fresh pairs, three-way agreement cut wrong finishes from 9 to 0 and cost 11 verified finishes (107 to 96) under scripted repair. The full fresh agent run timed out after 54 of 128 episodes. We report no full score. Separately, Linkup informed 64 Python version pairs. The scripted teacher passed 512 cases. Glimmer has no score on them.

**Reproduce from the checkout root.** The CPU command replays Glimmer review from saved actions. The H200 command scores the original and selected writer only. First follow the [mount and image instructions](metric_twins/claims/act/forecast/scale/RERUN.md). Three H200 evaluations matched both saved action logs exactly. The partial refit ran 20 of 234 steps. Loss first visibly differed at step three for an unresolved reason. Full retraining remains unverified.

```sh
python -m competition.metric_twins.claims.act.forecast.scale.thresholds --selected
# H200 with the selected adapter mounted
bash competition/metric_twins/claims/act/forecast/scale/compare.sh /tmp/repair-eval /tmp/selected
```

[Image and weights](metric_twins/claims/act/forecast/scale/RERUN.md) · [Results, attribution and spending](metric_twins/claims/act/forecast/DECEMBER.md) · [Review checklist](MORGAN_REVIEW.md). Public branch and links await approval.

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
