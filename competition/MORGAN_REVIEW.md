# Morgan’s release decision · Metric Twins

**Keep candidate 1. Nothing submitted.** [Official cutoff](https://github.com/whitecircle/halo/blob/4a6c0a60420262c1da8de11b32277a0d1bc1581b/README.md) · **Sunday, December 13, 2026, 11:59 PM Pacific** (December 14, 07:59 UTC).

**Read first** · [Judge brief](SUBMISSION.md) · [Article and interactive replay](space/index.html) · [X draft](X_DRAFT.md) · [Results and costs](metric_twins/claims/act/forecast/DECEMBER.md)

### What to claim

**Two wrong claims among 3,326 accepted finishes.** Across three writers on the same 179 pairs, either vote withheld 122 wrong and 118 correct claims. The wrong share of all 4,296 attempts fell from 2.886% to 0.047%. The [paired reduction](metric_twins/claims/act/forecast/DECEMBER.md#uncertainty-and-shared-errors) was 2.840 percentage points (95% interval 2.025–3.678).

| Saved replay | Verified | Wrong | Unresolved |
| --- | ---: | ---: | ---: |
| Review and retry | 3442 | 124 | 730 |
| Require either extra vote | 3324 | 2 | 970 |
| Require both | 1829 | 0 | 2467 |

Both errors repeated one reversed substitution. Writer 503 was already wrong. Scripted retry replaced writer 593’s correct repair. These exploratory results cannot guarantee safety on new tasks.

### Decisions

- [ ] **Claim.** Recommend either vote. Unanimity withheld another 1,495 correct finishes to remove two errors.
- [ ] **Risk.** Accept and disclose the failed training safety criterion (384 additional wrong finishes) and development choice 503 at 40/179 held-out pairs. [Full retraining remains unverified](metric_twins/claims/act/forecast/scale/RERUN.md). Three evaluations matched. Loss diverged at step 3 of a 20/234-step refit.
- [ ] **Rights.** Confirm team, attribution, licenses, teacher use, redacted sessions, article and X copy. Explain omissions that may exclude agent-use awards.
- [ ] **Timing.** Review now and authorize release when ready. If you wait, everything stays private and no entry is submitted. Start December 12 in the morning and verify public access that day. Reserve December 13 for fixes. Allow more than one 30-minute App collection cycle before cutoff.

### Proposed Hub destinations

Names remain unreserved. All three artifact cards declare Apache 2.0. The model package contains writer 503. Extra votes replay from saved predictions.

| Upload folder | Destination | Manifest field |
| --- | --- | --- |
| selected | `morganlinton/metric-twins-glimmer-30b-503` | finetune.checkpoint |
| training | `morganlinton/metric-twins-repair-train` | finetune.dataset |
| evaluation | `morganlinton/metric-twins-repair-eval` | finetune.eval_data |
| competition/space | `morganlinton/metric-twins` | writeup |

### Publication order after approval

1. Use organizer setup for the direct public fork `morganlinton/halo`. Verify App access on both copies.
2. Publish the three Hub artifacts. Pin revisions, verify anonymous downloads and hashes, and document access.
3. Fill links and branch. Push reviewed code including the updated brief to public `work` with final review off. Keep the private copy and tag private.
4. Publish the Space. Test cards, links, demo and rerun signed out. Post the approved Space link on X.
5. Complete [the manifest](submission.yaml), including post, writeup, partner links and session disclosure. Remove draft wording. Recheck schema, secrets and size.
6. Read section 7 together. Only with separate approval set `final_review: true`. Push identical final commits to both copies. Verify hashes and public access.
