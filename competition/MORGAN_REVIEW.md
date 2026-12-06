# Morgan’s release decision · Metric Twins

**Keep candidate 1. Nothing submitted.** [Deadline](https://whitecircle.notion.site/p/How-to-submit-426c3dbe979081f7af37c3387c946dd8) · **December 13, 11:59 PM Pacific**. The [guide](https://whitecircle.notion.site/Halo-Competition-Participant-Guide-426c3dbe979081339184c8e3efef870d) supersedes the checkout date.

**Read first** · [Judge brief](SUBMISSION.md) · [Article and interactive replay](space/index.html) · [X draft](X_DRAFT.md) · [Results and costs](metric_twins/claims/act/forecast/DECEMBER.md)

**Lead with 2 wrong claims in 3,326 accepted finishes.** Both repeated the same reversed substitution. Across 4,296 replay attempts, either vote withheld 122 wrong and 118 correct claims, leaving 970 unresolved. The [paired reduction](metric_twins/claims/act/forecast/DECEMBER.md#uncertainty-and-shared-errors) was 2.840 percentage points (95% interval 2.025–3.678). Below is the selected writer alone.

| Selected writer 503 | Verified | Wrong | Unresolved |
| --- | ---: | ---: | ---: |
| Trained Glimmer alone | 686 | 443 | 303 |
| Independent review and scripted retry | 1008 | 39 | 385 |
| Also require either extra vote | 1004 | 1 | 427 |
| Require both extra votes | 865 | 0 | 567 |

### Decisions before travel

- [ ] **Timing.** Review December 6. Nothing publishes automatically. If waiting, reserve December 12 for every step below. That leaves one day for fixes. Allow at least 30 minutes for App collection.
- [ ] **Claim.** Lead with review and retry. Keep [combined rules](metric_twins/claims/act/forecast/DECEMBER.md#combined-rules-and-the-decision-frontier) exploratory. Across three writers, reverse kept 3,442 verified and left 65 wrong. Adding disagreement left 3,422 and 47. Either vote gave 3,324 and 2 with or without reverse. Unanimity cost another 1,495 correct finishes for two fewer errors. Prefer either when false finishes are costly.
- [ ] **Risk.** Accept and disclose the limits. Prediction training failed safety with 384 extra wrong finishes. Development choice 503 solved 40/179 held-out pairs. Three evaluations matched. [Independent retraining](metric_twins/claims/act/forecast/scale/RERUN.md) remains unverified after unexplained drift at step 3 of a 20/234-step check. Top-five entries face retraining.
- [ ] **Release.** Approve team, attribution, teacher rights, licenses, article, X copy and redacted sessions. Explain omissions that may exclude agent-use awards.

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
6. Read section 7 together. Only with separate approval enable final review. Push identical final commits to both copies. Verify hashes and public access.
