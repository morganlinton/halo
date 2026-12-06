# Metric Twins · Can a coding agent tell when it is done?

**Track** · Meta post-training (`ft-meta`), `meta-models/Muse-Glimmer-30B`. Modal and Nebius best-use entries. Proposed public branch `work`.

Team lead: @morganlinton

**What changed and why.** A passing test can miss a broken Python wrapper. We used Halo LoRA to teach Glimmer to predict behavior before editing. Guided original Glimmer independently predicts what to test. In retrospective replay, review and one scripted retry cut wrong finishes from **443 to 39**.

**Result.** Prediction failed our safety criterion. Against ordinary training it solved 346 versus 271 of 537 pair attempts (+13.97 percentage points) but made **384 more wrong finishes** (589 versus 205 across 4,296 installations per arm). The same 179 held-out pairs recur across three seeds. Both requests must pass on all four installations. Our primary comparison added labels and solved 144/537.

We kept development seed 503 at 40/179 held-out whole pairs. Original Glimmer timed out throughout. Guided original with scripted actions solved 134 pairs. All 443 wrong finishes began with a wrong prediction.

| Retrospective policy, 1,432 installations | Verified | Wrong | Unresolved |
| --- | ---: | ---: | ---: |
| Selected writer | 686 | 443 | 303 |
| Guided review alone | 651 | 0 | 781 |
| Guided review and scripted retry | 1008 | 39 | 385 |
| Require at least one of two other adapters to agree | 1004 | 1 | 427 |
| Require both to agree | 865 | 0 | 567 |
| DeepSeek review and retry | 984 | 0 | 448 |
| DeepSeek and script alone | 1212 | 0 | 220 |

DeepSeek also used scripted repair. Unresolved includes timeouts and withheld claims. Retrying fixed 357 wrong repairs but broke 3 correct ones. Extra votes only filter claims. The exploratory middle rule left one error. Unanimity withheld that error and 139 more correct finishes.

**Limits.** All 39 wrong retries followed incorrect reviewer predictions. Both helpers needed repair in 38. In 20 the reviewer predicted exactly the opposite request. ARC-Easy fell from 32/32 to 30/32. On 16 fresh pairs with scripted repair, agreement cut errors from 9 to 0 and cost 11 verified finishes (107 to 96). The fresh writer finished 54 of 128 episodes before timeout, so has no full score. Linkup informed 64 Python version pairs. The scripted teacher passed 512 cases. Glimmer has no score there.

**Full retraining remains unverified.** Loss first visibly differed at step three of a 20/234-step refit. The cause is unknown. Three saved-weight evaluations matched both action logs.

**How to reproduce.** Replay review on CPU. For the writer comparison, [mount weights in the pinned image](metric_twins/claims/act/forecast/scale/RERUN.md) and allow 42 minutes plus setup on one H200. Training used length 1,024 and microbatch 1 with 18 accumulation steps. Greedy evaluation used seed 41 and batches up to 24.

```sh
python -m competition.metric_twins.claims.act.forecast.scale.thresholds --selected
# H200 with the selected adapter mounted
bash "${METRIC_TWINS_ROOT:-.}/competition/metric_twins/claims/act/forecast/scale/compare.sh" /tmp/repair-eval /tmp/selected
```

**What it builds on.** Halo’s Glimmer recipe, Meta weights and Nebius teacher outputs. See [all credits and revisions](submission.yaml), [seed results and spending](metric_twins/claims/act/forecast/DECEMBER.md) and [pending publication steps](MORGAN_REVIEW.md).

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
