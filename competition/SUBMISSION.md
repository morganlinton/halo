# Metric Twins · Teaching AI to measure AI

Meta post-training (`ft-meta`) · `meta-models/Muse-Glimmer-30B` · Private draft

Which coding agent passed tests most often per attempt? On one synthetic log, Glimmer silently required reviewer approval too. That extra condition changed the winning model and effort. We trained Glimmer with Halo LoRA on questions that distinguish retries, approvals, costs and pass rates. A pair earns a point only if both SQL answers match every reference on all four logs.

**Original quiz.** Original Glimmer solved 4 of 24 pairs on unseen layouts and wording. The ordinary adapter chosen before evaluation solved 14. Runnable wrong answers fell from 24 to 12 of 48. [Fresh training](metric_twins/effort/audit/results/README.md) also solved 14 pairs. Reloading the saved weights reproduced every prediction.

**What pairing changed.** Ordinary training led on [development](metric_twins/effort/results/README.md). On the [original quiz](metric_twins/effort/held_out/README.md), ordinary training solved 14, 18 and 18 pairs. Putting twins in the same conversation solved 18, 18 and 20. All extra wins involved pass rates.

**Transfer limit.** With worked examples, twins solved 21 of the same 24 pairs across all training seeds. Ordinary training solved 9 consistently and [shuffled pairs](metric_twins/effort/audit/COMPARISON.md) solved 18. This comparison is retrospective. On a [fresh synthetic routing quiz](metric_twins/effort/audit/PROTOCOL.md) with the same examples, original Glimmer beat every trained ordinary and twin adapter. It solved 9 of 10 against 5 for the selected adapter. One shuffled run tied original Glimmer. We kept the original selection. The experiments measure SQL correctness on fictional data.

**Reproduce.** Put the downloaded adapter files in `/tmp/selected`. For the saved result, run `python -m competition.metric_twins.effort.reserved /tmp/mt-eval --adapter /tmp/selected --seed 41`. Replace the adapter option and path with `--base` for original Glimmer. Fresh training uses `bash competition/metric_twins/effort/reproduce.sh /tmp/mt-reproduce`. Use fresh directories in the pinned Halo image. For an offline replay and dashboard, run `bash competition/metric_twins/effort/audit/replay.sh /tmp/replay`.

We reused Halo's Glimmer recipe and our SQLite evaluator. Hugging Face Jobs ran this comparison. Nebius designed [four-call test logs](metric_twins/effort/audit/witness/README.md) for a separate audit. We [tested the frozen logs on fresh predictions](metric_twins/effort/audit/witness/PROSPECT.md). On Modal we tested [one-cell examples](metric_twins/effort/audit/cell/README.md) and [rankings on METR records](metric_twins/effort/audit/cell/FIELD.md). Modal and Nebius supported [earlier experiments](metric_twins/effort/PLATFORMS.md). A [clean scoring replay](metric_twins/effort/held_out/verification.json) matched every prediction. The evaluator comes from this entry. Public artifacts and the public fork branch remain pending.

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
