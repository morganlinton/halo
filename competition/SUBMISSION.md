# Metric Twins · Can a coding agent tell when it is done?

**Track** · Meta post-training (`ft-meta`), `meta-models/Muse-Glimmer-30B`. Modal and Nebius best-use entries. Proposed public branch `work`.

Team lead: @morganlinton

## Two wrong claims among 3,326 accepted finishes

A wrong finish means the agent said “done” on a broken repair. Halo LoRA taught Glimmer to predict two Python functions before editing. Original Glimmer independently predicted the goal. A script checked the patch and could retry once.

Across three writers on the same 179 pairs, requiring either extra adapter to agree withheld 122 wrong and 118 correct claims. That left **3,324 verified, 2 wrong and 970 unresolved**. Wrong claims fell from 2.886% to 0.047% of all attempts. The paired reduction was 2.840 percentage points (95% bootstrap interval 2.025–3.678). Among accepted finishes, 0.060% were wrong.

**Both errors repeated one installation.** Writers 503 and 593 passed when voter 547 backed replacing `:` with `Q` instead of `Q` with `:`. [Intervals and family breakdown](metric_twins/claims/act/forecast/DECEMBER.md#uncertainty-and-shared-errors) keep repeated observations together. These exploratory estimates apply to the tested families.

### Selected writer · 443 → 39 → 1 → 0 wrong finishes

| Retrospective policy, 1,432 installations | Verified | Wrong | Unresolved |
| --- | ---: | ---: | ---: |
| Selected writer | 686 | 443 | 303 |
| Guided review and scripted retry | 1008 | 39 | 385 |
| Require at least one of two other adapters to agree | 1004 | 1 | 427 |
| Require both to agree | 865 | 0 | 567 |
| Guided review alone | 651 | 0 | 781 |
| DeepSeek review and retry | 984 | 0 | 448 |
| DeepSeek and script alone | 1212 | 0 | 220 |

Retrying fixed 357 wrong repairs but broke 3 correct ones. Extra votes filter claims without editing code. The exploratory rule checks both extra adapters and accepts agreement from either. Requiring both withheld the last wrong finish and 139 more correct ones. Unresolved includes timeouts and withheld claims. DeepSeek used one prediction per request in this table. A separate exploratory second-call policy with Glimmer approval verified 1,336 finishes with zero wrong.

**Why agreement can fail.** All 39 wrong retries followed wrong reviewer predictions. Both helpers needed repair in 38. In 20 the reviewer predicted exactly the opposite request. In the [replayed example](space/index.html), two reviewers agreed to reverse a substitution.

Disagreement left 1,008 verified, 3 wrong and 421 unresolved for seed 503. [Combined rules](metric_twins/claims/act/forecast/DECEMBER.md#combined-rules-and-the-decision-frontier) did not improve either-vote approval across writers.

## The selected adapter solved 40/179 held-out pairs

We chose seed 503 on development data. A whole pair requires verified finishes for both requests on all four installations. Original Glimmer timed out throughout. Guided original with scripted actions solved 134 pairs. All 443 wrong finishes from the selected writer began with a wrong prediction.

**Prediction failed our safety criterion.** Across three seeds it solved 346 versus 271 of 537 pair attempts against ordinary training (+13.97 percentage points), with **384 more wrong finishes** (589 versus 205 across 4,296 installations per arm). Our primary experiment added explicit comparison labels and solved 144/537. For seed 547, review and retry increased wrong finishes from 27 to 42.

**Limits.** ARC-Easy fell from 32/32 to 30/32. On 16 fresh pairs with scripted repair, agreement cut errors from 9 to 0 and cost 11 verified finishes (107 to 96). The fresh agent run timed out after 54 of 128 episodes. We report no full score. Linkup informed 64 Python version pairs. The scripted teacher passed 512 cases. Glimmer has no score there.

**Full retraining remains unverified.** Three evaluations reproduced both saved action logs. A separate refit ran 20 of 234 steps. Loss first visibly differed at step three for an unknown reason.

**How to reproduce.** Replay review on CPU. For the writer comparison, [mount weights in the pinned image](metric_twins/claims/act/forecast/scale/RERUN.md) and allow 42 minutes plus setup on one H200. Training used length 1,024 and microbatch 1 with 18 accumulation steps. Greedy evaluation used seed 41 and batches up to 24.

```sh
python -m competition.metric_twins.claims.act.forecast.scale.thresholds --selected
# H200 with the selected adapter mounted
bash "${METRIC_TWINS_ROOT:-.}/competition/metric_twins/claims/act/forecast/scale/compare.sh" /tmp/repair-eval /tmp/selected
```

**What it builds on.** Halo’s Glimmer recipe, Meta weights and Nebius teacher outputs. See [all credits and revisions](submission.yaml), [seed results and spending](metric_twins/claims/act/forecast/DECEMBER.md) and [pending publication steps](MORGAN_REVIEW.md).

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
