# Morgan’s release decision · Metric Twins

**Private candidate `metric-twins-review-1`. Nothing submitted.** The [Participant Guide](https://whitecircle.notion.site/Halo-Competition-Participant-Guide-426c3dbe979081339184c8e3efef870d) and [submission instructions](https://whitecircle.notion.site/p/How-to-submit-426c3dbe979081f7af37c3387c946dd8) give **Sunday, December 13, 11:59 PM Pacific** (December 14, 07:59 UTC). They supersede the older checkout date. Aim to finish December 12. Allow at least one App collection cycle, about 30 minutes, plus time to fix links. Finish all GitHub and Hub pushes before cutoff.

**Read first** · [Judge brief](SUBMISSION.md) · [Article and interactive replay](space/index.html) · [X draft](X_DRAFT.md) · [Results and costs](metric_twins/claims/act/forecast/DECEMBER.md)

**Ready locally.** Chrome opened all three replay examples. The three Hub packages rebuilt byte for byte from the checkout plus the separately stored adapter. Both datasets loaded offline. Public links and anonymous downloads await release.

### Decisions only Morgan can make

- [ ] **Approve the claim.** Wrong finishes fell **443 → 39 → 1 → 0** in replay. The middle rule accepts either of two votes. Unanimity left 567 unresolved. Review hurt another seed. Prediction training failed safety with 384 additional wrong finishes. Keep development seed 503 at **40/179** held-out pairs.
- [ ] **Accept the retraining risk or fund a repeat.** Saved evaluation matched three times. [Independent retraining](metric_twins/claims/act/forecast/scale/RERUN.md) remains unverified. Loss differed at step three of a partial refit. [Top-five entries face retraining](https://whitecircle.notion.site/p/Post-training-426c3dbe9790812fb3bdc4af48a98549).
- [ ] **Approve public release.** Confirm authorship, team, attribution, licenses, teacher-use rights, article, X copy and account access. Approve only scanned, redacted agent sessions. Explain omissions in the manifest. Missing sessions can exclude agent-use awards.
- [ ] **Authorize final review separately**, after seeing section 7 and the completed public links.

### Destinations awaiting approval

The Hub account is `morganlinton`. These proposed names are unreserved. Cards include Apache 2.0 licensing and the planned Space link. Update all links if a name changes.

| Upload folder | Destination | Manifest field |
| --- | --- | --- |
| selected | `morganlinton/metric-twins-glimmer-30b-503` | finetune.checkpoint |
| training | `morganlinton/metric-twins-repair-train` | finetune.dataset |
| evaluation | `morganlinton/metric-twins-repair-eval` | finetune.eval_data |
| competition/space | `morganlinton/metric-twins` | writeup |

### Publication order after approval

1. Use organizer setup for the direct public fork `morganlinton/halo`. Check App access on both repositories. Keep the working repository private.
2. Upload each Hub artifact folder separately. Make the adapter and both datasets public. Pin their revisions, verify anonymous downloads and hashes, and add exact download instructions.
3. Fill artifact links and branch name. Push reviewed code with final review off to public branch `work`. Use the reviewed release commit descended from the private tag. Private `origin/work` is older. Keep the tag private.
4. Publish the static Space. Test the demo, links, cards and rerun access signed out. Publish the approved X post linking the Space.
5. Complete [the manifest](submission.yaml) with writeup, finetune.post, partner demo links as applicable and trajectory disclosure. Remove draft wording. Repeat schema, secret and size checks.
6. Read section 7 together. Only on separate approval set `final_review: true`, push identical final commits privately and publicly, then verify both remote hashes and public access.
