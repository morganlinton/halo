# Metric Twins · Can a coding agent tell when it is done?

**Track** · Meta post-training (`ft-meta`), `meta-models/Muse-Glimmer-30B`. Modal and Nebius best-use entries. Proposed public branch `work`.

Team lead: @morganlinton

## Two wrong claims among 3,326 accepted finishes

A wrong finish means the agent said “done” on a broken repair. We used Halo LoRA to train Glimmer to predict expected behavior before editing. Original Glimmer predicted it separately. A script checked the patch and could retry once.

Across three writers on the same 179 pairs, review and retry produced 3,442 verified, 124 wrong and 730 unresolved attempts. We then checked two extra adapters. Requiring at least one to agree withheld 122 wrong and 118 correct claims. That left **3,324 verified, 2 wrong and 970 unresolved**. The vote only decides whether to report completion.

Wrong claims fell from 2.886% to 0.047% of all attempts. The paired reduction was 2.840 percentage points (95% bootstrap interval 2.025–3.678). Among accepted finishes, 0.060% were wrong. These [exploratory intervals](metric_twins/claims/act/forecast/DECEMBER.md#uncertainty-and-shared-errors) resample whole pairs within the tested families.

**Both errors came from the same request and installation.** Voter 547 backed the reviewer’s reversed substitution. For input `Q-`, the request gives `:` and the reviewer predicts `Q`. Writer 503 was already wrong. Scripted retry replaced writer 593’s correct repair.

**Candidate 1 keeps either vote.** We designed the [DeepSeek safeguard](metric_twins/claims/act/forecast/DECEMBER.md#does-the-deepseek-veto-survive-a-change-in-coverage) after seeing both errors. It left 3,324 verified, 0 wrong and 972 unresolved, but both catches depended on adapter 593 and one installation. Retrying missing predictions blocked 38 correct finishes across all three writers (3,286 verified, 0 wrong, 1,010 unresolved). This remains exploratory.

**Training alone failed the safety criterion.** It produced 384 additional wrong finishes. The selected adapter solved 40/179 whole pairs. Full independent retraining remains unverified.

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

Retrying fixed 357 wrong repairs but broke 3 correct ones. Unanimity withheld the last error and 139 more correct finishes. Unresolved includes timeouts and withheld claims. DeepSeek used one prediction and scripted repair. Allowing a second call with Glimmer approval verified 1,336 finishes with zero wrong.

All 39 wrong retries followed wrong predictions. Both helpers needed repair in 38. In 20 the reviewer predicted exactly the opposite request. [Replay an example](space/index.html). A [disagreement filter](metric_twins/claims/act/forecast/DECEMBER.md#combined-rules-and-the-decision-frontier) left 1,008 verified, 3 wrong and 421 unresolved.

### What training achieved

We chose seed 503 on development data. It solved 40/179 held-out pairs. A whole pair requires verified finishes for both requests on all four installations. Original Glimmer timed out throughout. Guided original with scripted actions solved 134 pairs. All 443 wrong finishes from the selected writer began with a wrong prediction.

**Prediction failed our safety criterion.** Across three seeds it solved 346 versus 271 of 537 pair attempts against ordinary training (+13.97 percentage points), with **384 more wrong finishes** (589 versus 205 across 4,296 installations per arm). Our primary experiment added explicit comparison labels and solved 144/537. For seed 547, review and retry increased wrong finishes from 27 to 42.

**Limits.** ARC-Easy fell from 32/32 to 30/32. On 16 fresh pairs with scripted repair, agreement cut errors from 9 to 0 and cost 11 verified finishes (107 to 96). The fresh agent run timed out after 54 of 128 episodes. We report no full score. Linkup informed 64 Python version pairs. The scripted teacher passed 512 cases. Glimmer has no score there.

**Full retraining remains unverified.** Three evaluations reproduced both saved action logs. A separate refit ran 20 of 234 steps. Loss first visibly differed at step three for an unknown reason.

**Reproduce.** Follow the [clean checkout, tests, replay and package checks](metric_twins/claims/act/forecast/scale/RERUN.md). The CPU commands read saved predictions. The writer comparison needs separate weights and one H200 for 42 minutes plus setup.

```sh
python -m competition.metric_twins.claims.act.forecast.scale.risk
python -m competition.metric_twins.claims.act.forecast.scale.thresholds --selected
# H200 with the selected adapter mounted
bash "${METRIC_TWINS_ROOT:-.}/competition/metric_twins/claims/act/forecast/scale/compare.sh" /tmp/repair-eval /tmp/selected
```

**What it builds on.** Halo’s Glimmer recipe, Meta weights and Nebius teacher outputs. See [all credits and revisions](submission.yaml), [seed results and spending](metric_twins/claims/act/forecast/DECEMBER.md) and [pending publication steps](MORGAN_REVIEW.md).

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
