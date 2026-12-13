# Does it matter which two questions share a conversation?

We added this diagnostic while the routing job was running, before reading its scores. We already knew the original quiz scores. Treat this as exploratory. Keep the selected adapter and the routing comparison unchanged.

Use the three saved [shuffled controls](../decisions/PLAN.md). They saw two questions in each conversation, with the second question rotated to another metric on the same project. The training answers and total token inventory match twins. Order and optimization noise can still affect the result.

Compare each control with the corresponding twin seed on the original plain quiz and both routing prompts. Also report original worked results, where only seed 41 has a matched twin. Keep all four blocks separate. Report pairs, singles, runnable queries and runnable errors. No selection, tuning or additional training. A consistent advantage would require positive pair differences at every matched seed on both quizzes. Mixed outcomes leave a general matching benefit unresolved.

The predictor, fixed seed, batch boundaries and generation cap match the routing job. Each block contains a multiple of four prompts. IDs stay outside the chat text. Run the CPU replay with `competition/glimmer_repair/effort/audit/control` as the only argument to `python -m competition.glimmer_repair.effort.audit.control`. Generating again requires a fresh output directory and `--adapters` pointing to all three original controls.

## Complete the worked comparison

After seeing 23/24 for twin seed 41 and before reading shuffled results, extend the original worked prompt unchanged to the four remaining saved ordinary and twin adapters. Use all three seeds in the comparison to shuffled training. This is a retrospective extension. Report all six scores even if the initial result fails to repeat. Keep the original candidate and the prespecified routing comparison. The winner analysis remains scoped to the original audit arms.
