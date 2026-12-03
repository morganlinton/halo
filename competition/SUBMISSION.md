# Metric Twins

**Teaching AI to measure AI**

Meta post-training (`ft-meta`) · `meta-models/Muse-Glimmer-30B` · Development draft

How many issues passed tests on the first attempt? How many passed after retries? An analyst can write valid SQL for the wrong question. We use Halo LoRA to teach Glimmer to measure coding-agent workflows from synthetic logs. SQLite checks both answers across logs that expose different mistakes.

Original Glimmer solved 4 of 16 development pairs. Ordinary training solved 14, 14 and 12. Training on the same answers in paired conversations solved 14, 16 and 8. Both methods improved on this quiz. We found no consistent advantage for pairing. The [evidence](metric_twins/effort/results/README.md) includes every run, a wording check and a replayable error analysis.

Replacing repeated examples with identifier practice reduced consistency. Across both phrasings, ordinary training went from 36 to 32 correct pairs across three runs and paired training went from 34 to 24. In an exploratory check, adding field descriptions brought the earlier ordinary recipe to 44. The [full comparison](metric_twins/effort/key_results/README.md) records all seeds, losses and controls. We retain the earlier ordinary recipe for further verification.

In a [reproduction check](metric_twins/effort/rehearsal/README.md), the saved ordinary adapter again solved 14 pairs. Retraining with the same seed solved 11. All models scored 32 of 32 on a small ARC-Easy check. The [reserved comparison plan](metric_twins/effort/FINAL_PROTOCOL.md) fixes the original adapter and prompt.

The [experiment instructions](metric_twins/effort/README.md) cover CPU replay and the full development comparison, `bash competition/metric_twins/effort/compare.sh /tmp/mt-comparison`. We reused Halo's Glimmer recipe and the SQLite evaluator from our earlier experiments. Hugging Face Jobs ran this comparison. Modal and Nebius supported the earlier experiments.

The quiz uses fictional agents and a small number of database designs. It cannot tell engineers which real model to buy. Reserved evaluation, final reproduction, public links and the public fork branch are pending.

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
