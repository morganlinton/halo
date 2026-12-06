# Morgan’s publication checklist · Metric Twins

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

### Morgan’s approvals

- [ ] Keep either vote. Unanimity withheld another 1,495 correct finishes. The [DeepSeek check](metric_twins/claims/act/forecast/DECEMBER.md#can-another-model-catch-the-shared-error) caught both errors only with adapter 593. Keep it exploratory.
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

All times Pacific. Nothing happens automatically. If waiting until December 12, start that morning and finish that day. Reserve December 13 for recovery.

1. **Morning.** Check Hub ownership and names. Run current organizer setup with `--name halo_competition` for the direct public fork `morganlinton/halo`. Verify both App installations. Keep the private copy and tag private.
2. Upload each artifact separately. Make public, record immutable revisions and download signed out into empty folders. Verify [all hashes](metric_twins/claims/act/forecast/scale/HUB_SHA256SUMS), cards, licenses, adapter and dataset splits. Add pinned download instructions.
3. Fill artifact links and branch. Push the reviewed descendant to public `work` with final review off. Private `origin/work` is older. Never push all branches or tags.
4. **Afternoon.** Publish the Space. Test demo, code, cards and downloads signed out. Only then post the approved Space link on X.
5. Complete [manifest](submission.yaml) links, partner demo and session disclosures. Remove draft wording. Repeat schema, replay, size and secret checks.
6. **Before evening.** Read section 7 with Morgan. Only on separate approval enable final review. Push identical final commits privately and to public `work`. Verify both hashes and anonymous access. Allow multiple 30-minute App cycles. Finish all pushes before cutoff.

**If blocked**, leave final review off. For a name collision, approve a replacement and update every card, link and manifest reference. For failed uploads, retry missing files and verify a fresh download. Regenerate hashes only for intentional reviewed changes. Delay X and submission until all checks pass. Never force-push or change private visibility.
