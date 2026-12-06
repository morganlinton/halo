# Metric Twins · Did the coding agent finish?

Meta post-training (`ft-meta`) on `meta-models/Muse-Glimmer-30B`. An agent can pass its checks and still leave a requested outcome unverified. We used Halo’s Glimmer LoRA recipe to teach the reviewer to mark each outcome verified, failed or unverified before giving a verdict. The private candidate uses varied practice and seed 41.

On written handoffs, original short-answer Glimmer solved 0 of 16 whole stories. The trained reviewer solved 12. Each story requires exact marks and verdicts across all endings. Original Glimmer with room to reason solved 14. Both short reviewers caught every unsupported written claim. The main gain was identifying what remained.

Across the exploratory combined panels, the selected adapter reduced unsupported approvals from 22 to 9 of 152 and raised correct approvals from 47 to 52 of 60. Two additional training runs made 9 and 28 unsupported approvals. All improved exact open reviews. Approval safety varied by run. The fresh executable test missed its target. The examples are synthetic and correlated. We provide the requested outcomes. The reviewer cannot infer intent or certify arbitrary work. See [all training seeds, controls and misses](metric_twins/claims/finish/FINDINGS.md).

In the pinned Halo image on an H200, place the varied adapter at `/tmp/selected` and run from the entry checkout with a fresh output path.

```sh
bash competition/metric_twins/claims/finish/compare.sh /tmp/finish-evaluation /tmp/selected
```

[Reproduction](metric_twins/claims/finish/README.md) includes offline replay. The [verification record](metric_twins/claims/finish/verification.json) lists outstanding upstream convention failures. We reused Halo, Meta’s weights and ARC-Easy for a small general check. Modal ran the comparisons. [Platform history](metric_twins/effort/PLATFORMS.md) separates earlier Nebius and Hugging Face work. A [separate coding pilot](metric_twins/claims/act/FINDINGS.md) tests whether Glimmer can perform repairs itself. Public artifacts, the writeup, the post and the public fork branch remain pending.

[Repair experiments](metric_twins/claims/act/forecast/FINDINGS.md) tested a separate adapter without worked answers. Executable predictions helped when the prediction itself could serve as the patch. Changed helpers broke that shortcut. Glimmer often stopped despite visible mismatches. An [independent check](metric_twins/claims/act/forecast/REVIEW.md) caught many false stops. Its advantage over original Glimmer varied by task.

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
