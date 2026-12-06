# Morgan’s release decisions

The entry is private. The [Participant Guide](https://whitecircle.notion.site/Halo-Competition-Participant-Guide-426c3dbe979081339184c8e3efef870d), [submission instructions](https://whitecircle.notion.site/p/How-to-submit-426c3dbe979081f7af37c3387c946dd8) and [FAQ](https://whitecircle.notion.site/p/FAQ-426c3dbe979081c080b1e974e1f9f6d2) agree on **December 13 at 11:59 PM Pacific**, superseding the older checkout date.

- [ ] **Scientific claim.** Approve the [brief](SUBMISSION.md) and development choice of seed 503. Prediction failed the safety criterion. Review adds inference and sometimes declines to finish. DeepSeek plus scripted repair was stronger. Decide whether to accept the [unverified refit](metric_twins/claims/act/forecast/scale/RERUN.md) or fund a complete repeat. The [post-training guide](https://whitecircle.notion.site/p/Post-training-426c3dbe9790812fb3bdc4af48a98549) says the organizers retrain the top five.
- [ ] **Rights and privacy.** Confirm the team, attribution, provider permissions and agent disclosure. Approve only reviewed, sanitized session exports. The post-training guide requests trajectories. The submission instructions say entries without them are recorded but lose eligibility for awards that assess agent use. Explain any inability to export in the manifest.
- [ ] **Publication.** Approve the destinations below, App permissions, public artifacts, article and X post. The private working repository stays private.
- [ ] **Final submission.** Review section 7 and the completed links before separately authorizing final review and the matching pushes.

**Review together** · [Submission](SUBMISSION.md) · [Space article and replay](space/index.html) · [X copy](X_DRAFT.md) · [Manifest](submission.yaml). Open the HTML locally to try the three inputs. The article and post are private drafts for Morgan to edit. Their proposed public links are intentionally inactive. Check them again if any destination changes.

## Proposed destinations

The signed-in Hub namespace is confirmed. These names were unused when checked on December 6. Nothing is reserved. The card links point to the proposed Space and will resolve only after publication.

| Artifact | Destination | Manifest field |
| --- | --- | --- |
| Selected LoRA | `morganlinton/metric-twins-glimmer-30b-503` | `finetune.checkpoint` |
| Practice | `morganlinton/metric-twins-repair-train` | `finetune.dataset` |
| Development and test | `morganlinton/metric-twins-repair-eval` | `finetune.eval_data` |
| Article and demo | Space `morganlinton/metric-twins` | `writeup` and applicable partner links |
| Final code | Direct Halo fork `morganlinton/halo`, branch `work` | Branch in SUBMISSION.md |

**Branch check.** Take the reviewed commit from private `origin/codex/metric-twins-muse`. The existing private `origin/work` points to older work. Use the reviewed commit as the source for the public fork’s `work` branch. Never push to the organizer remote.

## Release order after approval

1. **Fork and permissions.** Use organizer setup for the direct public fork. Check the App on both repositories and team-only collaborators. Scan history and review any sanitized session archive before public access.
2. **Hub artifacts.** Use the [offline package](metric_twins/claims/act/forecast/scale/RERUN.md). Upload only the contents of `selected`, `training` and `evaluation` to the corresponding repositories. Make them public. Record immutable revisions and verify downloads and hashes signed out.
3. **Code and article.** Fill the artifact links, public branch and download instructions. With release permission, push the reviewed code to the public branch with final review still off. Preserve history. Upload only the contents of `competition/space` to the static Space root. Check article, demo, cards and code links signed out.
4. **Post and manifest.** Publish the approved X text. Add its URL, Space, partner links and approved trajectory information. Remove private draft wording. Recheck schema, secrets, size and anonymous rerun access.
5. **Separate final approval.** Read section 7 together. Only after approval, enable final review and push the identical final commit privately and publicly. Verify both hashes before cutoff and allow time for App collection.

<details>
<summary>Field audit and remaining public links</summary>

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

</details>
