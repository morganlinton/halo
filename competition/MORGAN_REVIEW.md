# Morgan’s release decision · Metric Twins

**Keep private candidate 1. Nothing submitted.** The updated brief adds evidence above the unchanged tag `metric-twins-review-1`. The [Participant Guide](https://whitecircle.notion.site/Halo-Competition-Participant-Guide-426c3dbe979081339184c8e3efef870d) and [submission instructions](https://whitecircle.notion.site/p/How-to-submit-426c3dbe979081f7af37c3387c946dd8) give **Sunday, December 13, 11:59 PM Pacific** (December 14, 07:59 UTC). They supersede the older checkout date. Aim to finish December 12. Allow at least one App collection cycle, about 30 minutes, plus time to fix links. Finish all GitHub and Hub pushes before cutoff.

**Read first** · [Judge brief](SUBMISSION.md) · [Article and interactive replay](space/index.html) · [X draft](X_DRAFT.md) · [Results and costs](metric_twins/claims/act/forecast/DECEMBER.md)

**Ready locally.** Chrome opened all three replay examples. The three Hub packages rebuilt byte for byte from the checkout plus the separately stored adapter. Both datasets loaded offline. Public links and anonymous downloads await release.

### Decisions before travel

- [ ] **Timing.** Review today, December 6. If ready, authorize the public steps today and check the live links together. If you wait, nothing goes public automatically. Reserve December 12 for the entire sequence. Account, permission or upload problems would leave only December 13 to recover.
- [ ] **Headline.** Keep candidate 1. Lead with review and scripted retry cutting wrong finishes from 443 to 39 while verified finishes rose from 686 to 1,008. Either extra vote left one wrong. Unanimity left zero observed and 567 unresolved. These are retrospective tradeoffs. The [follow-up](metric_twins/claims/act/forecast/DECEMBER.md#decision-across-writers) left 1,008/3/421 verified/wrong/unresolved for the selected writer but cost 12 and 8 verified finishes elsewhere. One reverse match spared all verified finishes. Both detectors missed nine of nine transfer errors. Keep them as supporting research.
- [ ] **Risk.** I recommend disclosing and accepting the incomplete refit. Three evaluations matched. [Independent training](metric_twins/claims/act/forecast/scale/RERUN.md) ran only 20 of 234 steps and differed from step three. [Top-five entries face retraining](https://whitecircle.notion.site/p/Post-training-426c3dbe9790812fb3bdc4af48a98549). Prediction training failed safety with 384 extra wrong finishes. Development choice 503 solved 40/179 held-out pairs.
- [ ] **Permission.** Confirm team, credits, licenses, teacher rights, article and X copy. Approve only scanned, redacted sessions. Explain omissions, which can exclude agent-use awards. Authorize public release and reserve final review for a separate decision after section 7.

### Destinations awaiting approval

The Hub account is `morganlinton`. The three artifact cards declare Apache 2.0. Names are unreserved. Cards link to the planned Space. Update all links if a name changes.

| Upload folder | Destination | Manifest field |
| --- | --- | --- |
| selected | `morganlinton/metric-twins-glimmer-30b-503` | finetune.checkpoint |
| training | `morganlinton/metric-twins-repair-train` | finetune.dataset |
| evaluation | `morganlinton/metric-twins-repair-eval` | finetune.eval_data |
| competition/space | `morganlinton/metric-twins` | writeup |

### Publication order after approval

1. Use organizer setup for the direct public fork `morganlinton/halo`. Check App access on both repositories. Keep the working repository private.
2. Upload each Hub artifact folder separately. Make the adapter and both datasets public. Pin their revisions, verify anonymous downloads and hashes, and add exact download instructions.
3. Fill artifact links and branch name. Push reviewed code with final review off to public branch `work`. Use the reviewed descendant with the updated brief and manifest. Private `origin/work` is older. Keep the tag private.
4. Publish the static Space. Test the demo, links, cards and rerun access signed out. Publish the approved X post linking the Space.
5. Complete [the manifest](submission.yaml) with writeup, finetune.post, partner demo links as applicable and trajectory disclosure. Remove draft wording. Repeat schema, secret and size checks.
6. Read section 7 together. Only on separate approval set `final_review: true`, push identical final commits privately and publicly, then verify both remote hashes and public access.
