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

**Why keep either vote?** Of 970 handoffs, 365 timed out, 365 failed retry and 240 lacked a vote. [Timeout recovery](metric_twins/claims/act/forecast/scale/ROBUSTNESS.md#what-if-the-writer-stops-earlier) reached 3,614 / 2 / 680. Keep it exploratory. At shorter simulated cutoffs the retry itself admitted both familiar errors. The [stricter replacement rule](metric_twins/claims/act/forecast/COVERAGE.md#require-both-votes-on-replacement-repairs) with timeout retries gave 3,427 / 0 / 869. We designed it after seeing both errors and it lost correct finishes on two seeds. Keep it and the DeepSeek veto exploratory.

### Morgan’s approvals

- [ ] Approve the findings and limits. Prediction training failed the safety criterion with 384 additional wrong finishes. Writer 503 solved 40/179 held-out whole pairs. [Full retraining remains unverified](metric_twins/claims/act/forecast/scale/RERUN.md). Top-five entries face retraining. Loss diverged at step 3 of a 20/234-step refit. A full fit and paired check would cost about $7.51–$7.66 at recorded rates.
- [ ] Confirm team, attribution, base and teacher permissions, artifact licenses and any redacted sessions. Scan and redact sessions, including private access links. Explain any export limitation. Omission can exclude agent-use prizes.
- [ ] Approve release timing, public code, destinations, article and X copy. Final review needs a separate decision at step 6.

### Destinations

The three artifacts declare Apache 2.0. Only writer 503 ships as weights. Other votes replay from logs.

| Upload folder | Destination | Manifest field |
| --- | --- | --- |
| selected | `morganlinton/metric-twins-glimmer-30b-503` | finetune.checkpoint |
| training | `morganlinton/metric-twins-repair-train` | finetune.dataset |
| evaluation | `morganlinton/metric-twins-repair-eval` | finetune.eval_data |
| competition/space | `morganlinton/metric-twins` | writeup |

### Publish December 12 Pacific after approval · reserve December 13 for recovery

1. **Morning.** Check names and collaborators. Use organizer setup with `--name halo_competition`. Verify direct fork `morganlinton/halo` and App access on both copies.
2. Publish the three artifacts. Pin revisions. Download signed out. Verify [13 hashes](metric_twins/claims/act/forecast/scale/HUB_SHA256SUMS), licenses, adapter load and splits (4,212 train, 48 validation, 179 test).
3. Push approved HEAD to public `work` with review off. Local `work` is stale. Keep private origin and tag private.
4. **Afternoon.** Publish Space. Test demo and links signed out. Post approved Space link on X.
5. Fill the four fields above, `finetune.post` and `partner.url`. Confirm partner video and session requirements. Pin revisions, name public `work`, remove draft wording and link retrospective `COVERAGE.md` in quoted `extra`. Reserve one manifest commit. Count all new staged blobs before committing.
6. **Morgan only.** Read [section 7](submission.yaml) together. Require separate approval before enabling `final_review`. Check schema, replay, secrets and projected history under 100 MB. Commit once. Push identical private and public commits. Verify matching hashes, signed-out access and App installation. Allow several 30-minute collection cycles. Stop all pushes at cutoff.

**If blocked**, keep review off. Resolve names with Morgan, update links and recheck downloads before proceeding. Never force-push.
