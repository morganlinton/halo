# Metric Twins · Can a coding agent tell when it is done?

Meta post-training (`ft-meta`) on `meta-models/Muse-Glimmer-30B`. Two Python wrappers pass the public check. Either one may still be wrong. We reverse the request and change the installed helpers to see whether the agent fixes exactly what needs fixing.

We used Halo LoRA to teach Glimmer to write an executable prediction before it sees the wrappers’ outputs. It can probe, edit, check and stop. An independent checker searches for an input that disproves the repair. A whole pair requires correct finishes in both directions on every installation.

On development, ordinary practice verified 376, 376 and 375 of 384 cases. Predicting first verified 384, 380 and 380. Adding explicit disagreement labels verified 372, 372 and 377. We chose the first prediction-only seed, 503, before reading held-out scores. The primary test compares disagreement labels with ordinary practice. Final scores are pending.

The selected adapter scored 30 of 32 on ARC-Easy against 32 for original Glimmer. Formatting rose from 26 to 32 of 32. The tasks share operation families and restrict Python expressions and actions. Prompt sensitivity and scripted controls matter when interpreting gains.

In the pinned Halo image on an H200, place the adapter and its digest in `/tmp/selected` and run from the entry checkout.

```sh
bash competition/metric_twins/claims/act/forecast/scale/compare.sh /tmp/repair-eval /tmp/selected
```

[Recipe and controls](metric_twins/claims/act/forecast/scale/README.md) · [Results and platforms](metric_twins/claims/act/forecast/DECEMBER.md). We reused Halo, Meta’s weights, Python API references and ARC-Easy. Nebius supplied synthetic requests. Linkup found version changes. Modal and Hugging Face ran training and evaluation. Public artifacts, writeup, post and public fork branch await review.

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
