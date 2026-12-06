# Metric Twins · Can a coding agent tell when it is done?

Meta post-training (`ft-meta`) on `meta-models/Muse-Glimmer-30B`. Two Python wrappers pass the public check. Either one may still be wrong. We reverse the request and change the installed helpers to see whether the agent fixes exactly what needs fixing.

We used Halo LoRA to teach Glimmer to write an executable prediction before it sees the wrappers’ outputs. It can probe, edit, check and stop. An independent checker searches for an input that disproves the repair. A whole pair requires correct finishes in both directions on every installation.

**Training duration reversed the result.** On 179 held-out pairs, ordinary training solved 148, 88 and 35 across three seeds. Adding prediction and explicit disagreement labels solved 14, 28 and 102. Our primary comparison failed. With two passes, comparison solved 171, 148 and 75 against 0, 21 and 28 for ordinary training. The second study used different providers per arm. Ordinary training deteriorated sharply. A [one-character counterexample](metric_twins/claims/act/forecast/scale/README.md#a-passing-test-with-a-one-character-counterexample) shows how a mistaken prediction can certify a broken patch.

**Selected model.** We chose prediction alone, seed 503, on development. It solved 40 pairs against zero for original Glimmer, which exhausted the action budget throughout. A stronger prompt with scripted actions solved 134 using original Glimmer. The selected adapter still signed off on 443 wrong repairs. On ARC-Easy it scored 30 of 32 against 32 for original Glimmer. Formatting rose from 26 to 32. These small checks and restricted Python tasks leave general coding ability open.

**Independent review caught errors at a cost.** In a retrospective replay, prompted original Glimmer predicted the required function. A script searched for a distinguishing input under the simulator’s helper rules. Across the two-pass comparison runs, this check admitted 1 of 315 wrong finishes and retained 3,348 of 3,750 correct ones. Checking only the first input admitted 10 wrong finishes and retained 3,372 correct ones. Rejection still leaves a repair to do.

Three paired H200 reruns reproduced both action logs byte for byte. In the pinned Halo image, place the adapter and its digest in `/tmp/selected` and run from the entry checkout.

```sh
bash competition/metric_twins/claims/act/forecast/scale/compare.sh /tmp/repair-eval /tmp/selected
```

[Recipe and controls](metric_twins/claims/act/forecast/scale/README.md) · [Results and platforms](metric_twins/claims/act/forecast/DECEMBER.md). We reused Halo, Meta’s weights, Python API references and ARC-Easy. Nebius supplied synthetic requests. Linkup found version changes. Modal and Hugging Face ran training and evaluation. Public artifacts, writeup, post and public fork branch await review.

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
