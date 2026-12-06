# Morgan’s release decisions

The entry is private. The [Participant Guide](https://whitecircle.notion.site/Halo-Competition-Participant-Guide-426c3dbe979081339184c8e3efef870d), [submission instructions](https://whitecircle.notion.site/p/How-to-submit-426c3dbe979081f7af37c3387c946dd8) and [FAQ](https://whitecircle.notion.site/p/FAQ-426c3dbe979081c080b1e974e1f9f6d2) agree on **December 13 at 11:59 PM Pacific**, superseding the older checkout date.

- [ ] **Scientific claim.** Approve the [brief](SUBMISSION.md) and development choice of seed 503. Prediction failed the safety criterion. Review adds inference and sometimes declines to finish. DeepSeek plus scripted repair was stronger. Decide whether to accept the [unverified refit](metric_twins/claims/act/forecast/scale/RERUN.md) or fund a complete repeat. The [post-training guide](https://whitecircle.notion.site/p/Post-training-426c3dbe9790812fb3bdc4af48a98549) says the organizers retrain the top five.
- [ ] **Rights and privacy.** Confirm the team, attribution, provider permissions and agent disclosure. Approve only reviewed, sanitized session exports. The post-training guide requests trajectories. The submission instructions say entries without them are recorded but lose eligibility for awards that assess agent use. Explain any inability to export in the manifest.
- [ ] **Publication.** Approve the destinations below, App permissions, public artifacts, article and X post. The private working repository stays private.
- [ ] **Final submission.** Review section 7 and the completed links before separately authorizing final review and the matching pushes.

## Proposed destinations

The signed-in Hub namespace is confirmed. These names were unused when checked on December 6. Nothing is reserved. The card links point to the proposed Space and will resolve only after publication.

| Artifact | Destination | Manifest field |
| --- | --- | --- |
| Selected LoRA | `morganlinton/metric-twins-glimmer-30b-503` | `finetune.checkpoint` |
| Practice | `morganlinton/metric-twins-repair-train` | `finetune.dataset` |
| Development and test | `morganlinton/metric-twins-repair-eval` | `finetune.eval_data` |
| Article and demo | Space `morganlinton/metric-twins` | `writeup` and applicable partner links |
| Final code | Direct Halo fork `morganlinton/halo`, branch `work` | Branch in SUBMISSION.md |

## Release order after approval

1. Use organizer setup for the direct public fork. Verify App access to both repositories and team-only collaborators. Keep the full entry history for duplicate checks.
2. Prepare the three Hub folders with the [offline packager](metric_twins/claims/act/forecast/scale/RERUN.md). Review licenses, cards, writeup URL and split contents. Publish only those folders to their respective destinations. Pin their public revisions in the rerun instructions and verify anonymous downloads, checksums and evaluation.
3. Publish the article and demo on the Space. Include team lead, sources and versions, method, limitations, reproduction and a “Platforms used” section with amounts for every service. Verify signed-out access and all card links. Publish the approved X post linking the article.
4. Fill the release fields below. Scan, redact, review and compress only relevant sessions before attachment. Recheck schema, secrets, file sizes and branch name.
5. Read section 7 together. Only with separate approval, enable final review, push matching commits to the private branch and named public branch, and verify both hashes before cutoff. Leave time for the App to record the private push.

## Field audit

| Template section | Private status and release work |
| --- | --- |
| 1 | Schema, track, partners, title, description and ancestor match the entry. |
| 2 | Command, recipe, hardware, GPU count and duration supplied. Saved comparison requires the adapter. Upstream also needs exported evaluator code. |
| 3 | Original 0 and selected 40 whole pairs out of 179. Three paired evaluation repeats. Point audit covers all 11,723 measurements. Review policies are retrospective. |
| 4 | Optimization defaults intentionally untouched. |
| 5 | Fit, data generator, teachers, recipe and single-model evaluation present. Fill the three Hub URLs above and `finetune.post`. |
| 6 | Modal and Nebius declared. Fill `partner.url` and `partner.video` with actual public demonstration links as applicable. |
| 7 | Review agents, reuse, artifacts, notes, limits and extra metadata. Supply writeup and sanitized trajectories or explain omission. Keep final review off pending approval. |

The brief covers the template sections and preserves the acknowledgment. Replace the proposed branch with the actual public branch and remove private status language at release. The [ledger](metric_twins/claims/act/forecast/DECEMBER.md) records controls, costs and incomplete runs.
