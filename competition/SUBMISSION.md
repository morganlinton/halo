# Metric Twins · When should a coding agent say “done”?

Meta post-training (`ft-meta`) · `meta-models/Muse-Glimmer-30B` · Modal and Nebius best-use entries · Proposed public branch `work`

Team lead: @morganlinton

## Two wrong claims among 3,326 accepted finishes

A patch can pass its tests and still implement the opposite request. On synthetic Python repairs, independent review and one scripted retry cut wrong finishes from **443 to 39** for our development-selected writer. Requiring agreement from either of two additional reviewers left one wrong claim. Requiring both left none. That **443 → 39 → 1 → 0** sequence describes one writer.

Across three writers on the same 179 pairs, we recommend either vote when a person can handle unresolved work. It withheld 122 wrong and 118 correct claims, leaving **3,324 verified, 2 wrong and 970 unresolved**. Unanimity cost another 1,495 correct finishes.

| Saved replay | Verified | Wrong | Unresolved |
| --- | ---: | ---: | ---: |
| Review and retry | 3442 | 124 | 730 |
| Either extra vote | 3324 | 2 | 970 |
| Both votes | 1829 | 0 | 2467 |

Guided original Glimmer predicts the requested behavior. A script challenges the patch against that prediction and can retry from scratch. Two Halo-trained adapters predict independently of the patch. Their votes only withhold claims. A separate checker grades the result.

Wrong finishes fell from 2.886% to 0.047% of attempts, a reduction of 2.840 percentage points ([paired 95% interval](metric_twins/claims/act/forecast/DECEMBER.md#uncertainty-and-shared-errors) 2.025–3.678). Among accepted finishes, 0.060% were wrong. Both errors repeat [one reversed substitution](space/index.html). Writer 503 was already wrong. Scripted retry replaced writer 593’s correct repair.

## What post-training contributed

Halo LoRA taught Glimmer to predict behavior before editing. Against ordinary training, average whole-pair accuracy rose by 13.97 percentage points. **Training failed our safety criterion with 384 additional wrong finishes.** We chose seed 503 on development data. It solved 40/179 held-out pairs. Original Glimmer timed out throughout. With guidance and scripted actions it solved 134 pairs.

The strongest use of trained predictions was checking claims. In [matched controls](metric_twins/claims/act/forecast/COVERAGE.md), votes caught most wrong finishes even without the trained writer. A separate scripted retry recovered most timeouts. Both analyses reuse the same tickets. The results log accounts for unresolved work, extra actions and regressions.

**Full retraining remains unverified.** Three evaluations reproduced saved actions. An independent fit stopped at step 20 of 234. Loss diverged at step three. The cause and final score are unknown.

## Reproduce

Run saved replay locally. The H200 command scores the selected writer against base with the adapter mounted. [Judge instructions](metric_twins/claims/act/forecast/scale/RERUN.md) cover the other two fits needed to regenerate votes. Only writer 503 ships as weights.

```sh
python -m competition.metric_twins.claims.act.forecast.scale.coverage
bash "${METRIC_TWINS_ROOT:-.}/competition/metric_twins/claims/act/forecast/scale/compare.sh" /tmp/repair-eval /tmp/selected
```

We reused Halo’s Glimmer recipe, Meta weights and Nebius teacher outputs. See [attribution](submission.yaml), [results and spending](metric_twins/claims/act/forecast/DECEMBER.md) and [release steps](MORGAN_REVIEW.md).

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
