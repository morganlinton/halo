# Metric Twins

Metric Twins tests whether training on two similar retail questions together helps a model choose the right SQL on an unfamiliar database. A $22 purchase with $15 of boots counts as $15 in boot sales and $22 in spending on purchases containing boots.

We use Meta's post-training track (`ft-meta`) with `meta-models/Muse-Glimmer-30B` and the December 2 Halo LoRA recipe. Each training method sees the same questions and correct SQL. The paired method puts the twins together in one conversation. The frozen quiz scores both questions separately across four databases. A pair earns credit only when both answers work on all four.

The [Glimmer comparison](metric_twins/muse/README.md) records the method, limits and reproduction commands. Headline results are pending. Earlier [Qwen practice results](metric_twins/results) motivated the spending quiz. The private branch is `codex/metric-twins-muse`. The public branch is pending.

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
