# Extra neither practice made Glimmer reject useful evidence

The [frozen comparison](../README.md) failed its advance rule against balanced training and original Glimmer. Across three matched seeds, extra practice prevented 53 false claims of completeness but added 160 false missing reports. That is 107 more errors across 576 repeated report decisions. The same 48 workflows appear in every seed. See [all runs and paired intervals](tables.md).

Two of the three extra practice models answered neither on all 384 prompts. They rejected every useful field. The middle seed solved 24 workflows exactly, one more than its balanced counterpart. It gained six workflows and lost five. Even there, false complete fell from 17 to 13 while false missing rose from 1 to 8.

Original Glimmer solved nine workflows exactly. Balanced training solved zero, 23 and three. Extra practice solved zero, 24 and zero. The earlier order practice adapters solved zero, three and zero on this new quiz. Neither the best seed nor comparisons across different quizzes establish a reliable improvement.

## Replay two cases

Open the offline viewer on sandbox. The balanced model from seed 41 calls both reports complete. The extra practice model rejects every field. The reference has launch records for everyone and lacks a teardown verdict for ID 710.

Switch to the two seed 42 models and select Right wins. On patch delivery, extra practice gets every field right. The filter also lets you inspect cases the balanced model won.

## Limits and next test

We changed both the frequency and wording of negative examples. Neither appeared in 62.5% of the new training answers and 25% of quiz answers. The quiz gives every workflow one field of each type. Real workflows can have other mixtures. No individual prediction sees the other fields. The same synthetic roster rules and event vocabulary patterns recur.

Keep the existing SQL candidate. A useful next test would hold the label mix at 25% each and replace easy irrelevant descriptions with plausible distractors. Use a separate development set to catch models that always give the same answer. Freeze that check before a fresh comparison and report every seed.

The [job record](job.json) covers the baseline, three saved controls and six new Halo adapters. The [raw scores](scores.json), predictions, training records and weight digests are private. The [previous run](../../results/README.md) contains the control metadata.
