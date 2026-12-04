# Metric Twins · Teaching AI to measure AI

Meta post-training (`ft-meta`) · `meta-models/Muse-Glimmer-30B` · Private draft

How many coding tickets passed tests? How many did reviewers approve? Glimmer can return plausible numbers for both while counting first attempts twice. We built synthetic logs where that shortcut sometimes works. A pair earns one point only when both SQL answers match on every log.

**Held-out result.** Original Glimmer solved 4 of 24 pairs. The Halo LoRA adapter selected before evaluation solved 14. Repeating greedy inference gave identical predictions. The [evidence](metric_twins/effort/held_out/README.md) includes every run, failure and replay command.

**Does pairing help?** We trained on the same answers in separate or paired conversations. Ordinary training led on [development](metric_twins/effort/results/README.md), so we fixed its first seed as the candidate. On unseen layouts and wording, ordinary training solved 14, 18 and 18 pairs. Twins solved 18, 18 and 20. All additional wins involved pass rates. The [walkthrough](metric_twins/effort/WALKTHROUGH.md) shows a win and a remaining cost error.

The [calculator pilot](metric_twins/effort/choices/MENU.md) and [rollout study](metric_twins/effort/choices/evidence/results/README.md) are exploratory. Training improved rollout decisions. Matching did not beat ordinary training on average.

In a separate [coverage study](metric_twins/effort/choices/coverage/results/README.md), training Glimmer to select records for a calculator improved completeness decisions. It still confused first response with resolution. [Event training](metric_twins/effort/choices/coverage/events/results/README.md) improved labeling but increased false claims of completeness. [Hiding the goal during training](metric_twins/effort/choices/coverage/events/independent/results/README.md) did not reliably fix this. [Extra negative examples](metric_twins/effort/choices/coverage/events/independent/neither/results/README.md) led to excessive rejection.

On [repeated executions](metric_twins/effort/decisions/results/README.md), twins, shuffled pairs and ordinary training tied on average with original Glimmer.

**Limits.** The fictional logs share metric concepts. [Identifier practice](metric_twins/effort/key_results/README.md) reduced development consistency. [Fresh training](metric_twins/effort/rehearsal/README.md) with the same seed solved 11 development pairs versus 14 for the saved adapter. All models in that check scored 32 of 32 on ARC-Easy.

**Reproduce.** For the saved result, run `python -m competition.metric_twins.effort.reserved /tmp/mt-eval --adapter /path/to/checkpoint --seed 41`. Replace the adapter option and path with `--base` for original Glimmer. Fresh training uses `bash competition/metric_twins/effort/reproduce.sh /tmp/mt-reproduce`. Use fresh directories in the pinned Halo image.

We reused Halo's Glimmer recipe and our SQLite evaluator. Hugging Face Jobs ran this comparison. Modal and Nebius supported [earlier experiments](metric_twins/effort/PLATFORMS.md). A [clean scoring replay](metric_twins/effort/held_out/verification.json) matched every prediction. The evaluator comes from this entry. Public artifacts and the public fork branch remain pending.

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
