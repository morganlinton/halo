# Metric Twins · When should a coding agent say it is done?

Meta post-training (`ft-meta`) on `meta-models/Muse-Glimmer-30B`. Team lead: @morganlinton

Two Python wrappers pass a weak public test. Either can still be wrong. We used Halo LoRA to teach Glimmer to predict the requested function before observing the installed helpers. It can probe, edit, check and stop. An independent checker searches for a counterexample. A whole pair requires correct finishes in both directions on all four installations.

**The safety criterion failed.** Across three seeds on the same 179 held-out pairs, prediction alone solved 346 of 537 pair attempts against 271 for ordinary training (+13.97 percentage points). Wrong finishes rose from 205 to 589 across 4,296 installations per arm, an increase of 384. Adding explicit comparison labels, our primary experiment, also lost to ordinary training after one pass. Two passes reversed that ranking as ordinary training deteriorated. Providers differed in the second comparison.

**The selected adapter** (prediction seed 503, chosen on development) solved 40/179 pairs. It verified 686 repairs, made 443 wrong claims and timed out 303 times. Original Glimmer exhausted the action budget throughout. Guided original Glimmer with scripted actions solved 134 pairs. The selected adapter scored 30/32 on ARC-Easy against 32/32 for original Glimmer.

**Can a second opinion help?** In retrospective replay, guided original Glimmer predicted the required behavior. A script tested a distinguishing input and retried rejected finishes. Requiring two other adapters to agree admitted 865 verified finishes and zero wrong ones. It repaired 315 mistakes, withheld 136 previously correct finishes and solved 38 whole pairs. This uses extra models and actions on previously examined synthetic tasks.

On 16 fresh pairs with scripted repair, unanimity reduced wrong finishes from 9 to 0 and verified finishes from 107 to 96. The full fresh agent run timed out. In a separate replay, DeepSeek predictions and the script alone verified 1,212 of 1,432 with zero wrong finishes. Adding the selected writer and retry verified 984 with zero wrong. The trained writer adds no demonstrated safety advantage here.

Three H200 reruns reproduced the selected and original action logs exactly. A partial retraining check matched the data and configuration. Loss diverged at step three. Mount the adapter with its digest at `/tmp/selected` in the pinned Halo image and run from the entry checkout.

```sh
bash competition/metric_twins/claims/act/forecast/scale/compare.sh /tmp/repair-eval /tmp/selected
```

[Recipe and controls](metric_twins/claims/act/forecast/scale/README.md) · [Results and platforms](metric_twins/claims/act/forecast/DECEMBER.md). We reused Halo, Meta weights, ARC-Easy and Python references. Nebius generated requests. Linkup found version changes. Modal and Hugging Face ran experiments. Public fork branch and publication links await review.

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
