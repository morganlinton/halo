# Morgan’s publication checklist · Metric Twins

**Keep candidate 1. Nothing submitted.** [Official cutoff](https://github.com/whitecircle/halo/blob/4a6c0a60420262c1da8de11b32277a0d1bc1581b/README.md) · **Sunday, December 13, 2026, 11:59 PM Pacific** (December 14, 07:59 UTC).

**Read first** · [Judge brief](SUBMISSION.md) · [Article and interactive replay](space/index.html) · [X draft](X_DRAFT.md) · [Results and costs](metric_twins/claims/act/forecast/DECEMBER.md)

**Two wrong claims among 3,326 accepted finishes.** Across three writers on the same 179 pairs, either vote withheld 122 wrong and 118 correct claims. The wrong share of all 4,296 attempts fell from 2.886% to 0.047%. The [paired reduction](metric_twins/claims/act/forecast/DECEMBER.md#uncertainty-and-shared-errors) was 2.840 percentage points (95% interval 2.025–3.678).

| Saved replay | Verified | Wrong | Unresolved |
| --- | ---: | ---: | ---: |
| Review and retry | 3442 | 124 | 730 |
| Require either extra vote | 3324 | 2 | 970 |
| Require both | 1829 | 0 | 2467 |

Both errors repeated one reversed substitution. Writer 503 was already wrong. Scripted retry replaced writer 593’s correct repair.

### Morgan’s approvals

- [ ] Keep either vote. Unanimity withheld another 1,495 correct finishes. The [DeepSeek check](metric_twins/claims/act/forecast/DECEMBER.md#can-another-model-catch-the-shared-error) caught both errors only with adapter 593. Longer retries withheld 38 correct finishes. Keep it exploratory.
- [ ] Accept disclosure of the failed training safety criterion (384 additional wrong finishes) and 40/179 held-out pairs for writer 503. [Full retraining remains unverified](metric_twins/claims/act/forecast/scale/RERUN.md). Loss diverged at step 3 of a 20/234-step refit.
- [ ] Confirm team, attribution, teacher rights, licenses and redacted session choices. Approve public code, artifacts, article and X copy. Reserve final review for step 6.

### Destinations

The three artifacts declare Apache 2.0. Only writer 503 ships as weights. Other votes replay from logs.

| Upload folder | Destination | Manifest field |
| --- | --- | --- |
| selected | `morganlinton/metric-twins-glimmer-30b-503` | finetune.checkpoint |
| training | `morganlinton/metric-twins-repair-train` | finetune.dataset |
| evaluation | `morganlinton/metric-twins-repair-eval` | finetune.eval_data |
| competition/space | `morganlinton/metric-twins` | writeup |

### Release in order after approval

All times Pacific. Nothing publishes automatically. Review now or run steps 1–6 on December 12. Reserve December 13 for recovery.

1. **Morning.** Check names and team. Use organizer setup with `--name halo_competition` for direct fork `morganlinton/halo`. Verify App access on both copies.
2. Publish artifacts. Pin revisions. Download signed out into empty folders. Verify [13 hashes](metric_twins/claims/act/forecast/scale/HUB_SHA256SUMS), licenses, adapter load and splits (4,212 train, 48 validation, 179 test).
3. Push approved HEAD to verified public `work` with final review off. Local `work` is stale. Keep the private copy and tag private.
4. **Afternoon.** Publish the Space. Test links and demo signed out. Post the approved Space link on X.
5. Stage pinned instructions, branch, URLs above, `finetune.post`, `partner.url`, applicable video and session disclosures. Remove draft wording. Save one manifest commit for release. History exceeds 98 MB of 100 MB. Reserve about 1.47 MB for the final manifest and check staged history before committing.
6. **Before evening.** Read [section 7](submission.yaml) together. Only with separate approval set `final_review: true`. Check schema, replay, secrets and projected size. Commit once. Push identical commits privately and publicly. Verify hashes and access. Allow multiple App cycles. Stop pushes at cutoff.

**Failure plan.** Keep final review off. Approve replacement names and update every link. Retry incomplete uploads and verify fresh downloads. Hold X and submission until checks pass. Never force-push.
