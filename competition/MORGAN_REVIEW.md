# Morgan’s publication checklist · Metric Twins

**Candidate 1 frozen. Awaiting publication approval.** [Official cutoff](https://github.com/whitecircle/halo/blob/4a6c0a60420262c1da8de11b32277a0d1bc1581b/README.md) · **Sunday, December 13, 2026, 11:59 PM Pacific** (December 14, 07:59 UTC).

**Read first** · [Judge brief](SUBMISSION.md) · [Article and interactive replay](space/index.html) · [X draft](X_DRAFT.md) · [Latest results](metric_twins/claims/act/forecast/COVERAGE.md) · [Earlier results and costs](metric_twins/claims/act/forecast/DECEMBER.md)

**2 errors among 3,326 accepted finishes.** Across three writers on 179 pairs, either vote withheld 122 wrong and 118 correct claims. Errors across 4,296 attempts fell from 2.886% to 0.047% ([paired reduction](metric_twins/claims/act/forecast/DECEMBER.md#uncertainty-and-shared-errors) 2.840 percentage points, 95% interval 2.025–3.678).

| Saved replay | Verified | Wrong | Unresolved |
| --- | ---: | ---: | ---: |
| Review and retry | 3442 | 124 | 730 |
| Require either extra vote | 3324 | 2 | 970 |
| Require both | 1829 | 0 | 2467 |

Writer 503 went from **443 wrong alone → 39 with retry → 1 with either → 0 with both**. Unanimity cost 1,495 correct finishes pooled. Both errors repeated one reversed substitution. Writer 503 was already wrong. Scripted retry replaced writer 593’s correct repair.

**[DeepSeek stays exploratory](metric_twins/claims/act/forecast/DECEMBER.md#does-the-deepseek-veto-survive-a-change-in-coverage).** We designed the veto after seeing both errors on one installation. Replay gave 3,324 / 0 / 972. Retrying missing predictions blocked 38 correct finishes across all writers (3,286 / 0 / 1,010).

**Where the 970 handoffs went.** A [separate timeout replay](metric_twins/claims/act/forecast/COVERAGE.md#what-happened-to-unresolved-work) recovered 290 correct finishes with no new observed errors. Keep this exploratory. With votes fixed, the extended writer beat starting directly with the script by only 22 correct finishes.

### Morgan’s approvals

- [ ] Approve the findings and limits. Prediction training failed the safety criterion with 384 additional wrong finishes. Writer 503 solved 40/179 held-out whole pairs. [Full retraining remains unverified](metric_twins/claims/act/forecast/scale/RERUN.md). Loss diverged at step 3 of a 20/234-step refit.
- [ ] Confirm team, attribution, base and teacher permissions, artifact licenses and any redacted sessions. Omitting logs can exclude agent-use prizes. Never share raw sessions or access links.
- [ ] Approve release timing, public code, destinations, article and X copy. Final review needs a separate decision at step 6.

### Destinations

The three artifacts declare Apache 2.0. Only writer 503 ships as weights. Other votes replay from logs.

| Upload folder | Destination | Manifest field |
| --- | --- | --- |
| selected | `morganlinton/metric-twins-glimmer-30b-503` | finetune.checkpoint |
| training | `morganlinton/metric-twins-repair-train` | finetune.dataset |
| evaluation | `morganlinton/metric-twins-repair-eval` | finetune.eval_data |
| competition/space | `morganlinton/metric-twins` | writeup |

### December 12 Pacific · reserve December 13 for recovery

1. **Morning.** Check names and collaborators. Use organizer setup with `--name halo_competition`. Verify direct fork `morganlinton/halo` and App access on both copies.
2. Publish the three artifacts. Pin revisions. Download signed out. Verify [13 hashes](metric_twins/claims/act/forecast/scale/HUB_SHA256SUMS), licenses, adapter load and splits (4,212 train, 48 validation, 179 test).
3. Push approved HEAD to public `work` with review off. Local `work` is stale. Keep private origin and tag private.
4. **Afternoon.** Publish Space. Test demo and links signed out. Post approved Space link on X.
5. Fill blank release fields above, `finetune.post`, `partner.url`, pins, branch and applicable disclosures. Remove draft wording. In the single release manifest commit, link the coverage analysis in a quoted extra field and label it retrospective. Check history including staged blobs before committing.
6. **Morgan only.** Read [section 7](submission.yaml) together. Require separate approval before enabling `final_review`. Check schema, replay, secrets and projected history under 100 MB. Commit once. Push identical private and public commits. Verify hashes and access well before cutoff.

**If blocked**, keep review off. Resolve names with Morgan, update links and recheck downloads before proceeding. Never force-push.
