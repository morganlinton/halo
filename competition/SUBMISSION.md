# Metric Twins

Metric Twins tests whether training on two similar retail questions together helps a model choose the right SQL on an unfamiliar database. A $22 purchase with $15 of boots counts as $15 in boot sales and $22 in spending on purchases containing boots.

We use Meta's post-training track (`ft-meta`) with `meta-models/Muse-Glimmer-30B` and the December 2 Halo LoRA recipe. Each training method sees the same questions and correct SQL. The paired method puts the twins together in one conversation. The frozen quiz scores both questions separately across four databases. A pair earns credit only when both answers work on all four.

The [Glimmer comparison](metric_twins/muse/README.md) records the method, limits and reproduction commands. On 24 held-out spending pairs, original Glimmer solved 13. Regular training solved 4, 4 and 0 across seeds 41, 42 and 43. Paired training solved 0 at each seed. Earlier [Qwen practice results](metric_twins/results) motivated the spending quiz. A [second comparison](metric_twins/spending_v2/README.md) crossed answer style with training method on a fresh quiz. Original Glimmer solved 2 pairs. With varied SQL, regular training solved 5, 0 and 6, and twins solved 10, 8 and 0. With uniform SQL, regular training solved 12, 12 and 8, and twins solved 0, 0 and 1. The private branch is `codex/metric-twins-muse`. The public branch is pending.

On the [third quiz](metric_twins/wording_pilot/README.md), base Glimmer solved 6 pairs. With reviewed Nebius wording, regular training solved 6, 15 and 13 pairs across seeds 41–43. Twins solved 8, 13 and 14. With original wording, regular training solved 10, 4 and 4, and twins solved 6, 3 and 0.

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
