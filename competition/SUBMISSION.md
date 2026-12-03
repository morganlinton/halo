# Metric Twins

Metric Twins tests whether training on two similar retail questions together helps a model choose the right SQL on an unfamiliar database. A $22 purchase with $15 of boots counts as $15 in boot sales and $22 in spending on purchases containing boots.

We used Halo's Glimmer LoRA recipe for Meta post-training (`ft-meta`) with `meta-models/Muse-Glimmer-30B`. The release candidate is the reviewed-wording twin adapter from seed 41, the first scheduled seed. We made the release choice after scoring. On the third quiz, base Glimmer solved 6 of 24 pairs. This adapter solved 8. The regular controls solved 6, 15 and 13 at seeds 41–43. The twin adapters solved 8, 13 and 14. Pairing had mixed effects. Earlier comparisons regressed or varied by seed. The quiz covers one spending distinction on two unseen layouts.

The [layout experiment](metric_twins/schema_practice/README.md) found that varying practice layouts helped on average. Pairing still varied by seed, and gains concentrated on one layout. In the [column experiment](metric_twins/columns/README.md), regular training led on average. Most wrong totals on the quantity layout matched counting each line once. We kept the release candidate unchanged.

[Modal development pilot](metric_twins/paraphrases/README.md) · [Fixed-receipt wording test](metric_twins/wording_control/README.md) · [Full comparison and methods](metric_twins/wording_pilot/README.md) · [First Glimmer experiment](metric_twins/muse/README.md) · [Second experiment](metric_twins/spending_v2/README.md). Nebius generated draft wording. Modal ran the CPU checks and the later training experiments. Hugging Face supplied the release training GPU. The synthetic records and SQLite reference queries were generated locally.

From the checkout root in the pinned Halo Hopper image, run `bash competition/metric_twins/release/reproduce.sh`. The [release notes](metric_twins/release/README.md) also cover evaluating a downloaded adapter. The public fork branch and publication links are pending.

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
