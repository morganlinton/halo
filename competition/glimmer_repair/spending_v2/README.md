# Does changing how the correct SQL is written help Glimmer?

This comparison uses 72 new practice pairs, eight development pairs and a fresh quiz of 24 pairs. It holds out both quiz layouts, all three quiz wording families, quiz products and dates. Each pair has four synthetic databases. The generator checks the reference against Python totals and every replacement query against the reference on every practice fixture. The earlier quiz stays retired.

## Plan frozen before quiz inference

Train four groups on the same questions, fixtures and turn order. Two groups get the original uniform SQL pattern and two get varied correct SQL. Within each style, one group gets separate conversations and the other sees the two questions together. The varied answers rotate through a direct sum, a conditional sum, a grouped subquery and a named intermediate result. Whole-purchase answers use receipt membership, an existence check or a group filter. Each style occurs on both meanings and all three practice layouts.

Use the [pinned Glimmer 30B recipe](../muse/train.py) on one H200. Train each group from the same original model at seeds 41, 42 and 43, with eight optimizer updates, an effective batch of 18 questions and one epoch. The token count of the gold SQL can change across writing styles. Within each style the two methods see exactly the same answer tokens. Use the unchanged single-question prompt and greedy 256-token decoder for all 13 models, including original Glimmer.

Before training, freeze the [hashes of the questions, databases and training files](fingerprints.json). Finish all 12 adapters before opening the quiz. Give a pair a point when both answers work on all four fixtures. At each seed, compare paired versus regular training under varied SQL, and varied versus uniform SQL separately for each training method. Report all runs and the original Glimmer score. The 24 pairs repeat three wording families across two layouts.

## Reproduce

From the checkout root in the Halo image, use an empty output directory for each command that creates data or predictions.

```bash
python3 -m competition.glimmer_repair.spending_v2.data /tmp/spending-v2
python3 -m competition.glimmer_repair.spending_v2.prepare /tmp/spending-v2 /tmp/rendered-v2
python3 -m competition.glimmer_repair.muse.train paired 41 /tmp/rendered-v2/varied /tmp/varied-paired-41
python3 -m competition.glimmer_repair.muse.score /tmp/spending-v2 /tmp/base-score --split test
python3 -m competition.glimmer_repair.muse.score /tmp/spending-v2 /tmp/paired-score --split test --adapter /tmp/varied-paired-41/checkpoint-8
```

## One practice pair

In the January 2070 mixed-basket fixture, “Include only charges for covers” gives **$566.86**. “Include every charge on orders with covers” gives **$827.28**. Both questions ask for a sum. The second includes the other products on those purchases. The first varied answer filters to the product before summing. The second uses a correlated `EXISTS` check to include every line on each qualifying purchase. The model answers in SQL and the evaluator checks integer cents.

To rescore the saved predictions without a GPU, rebuild the corpus and run `python3 -m competition.glimmer_repair.spending_v2.report /tmp/spending-v2 <results-directory>` with Python 3.12 on native Linux or macOS. Each score file lists the databases where the query failed.

## Results on the fresh quiz

Original Glimmer solved two of the 24 pairs. Regular training with the uniform SQL pattern scored highest at every seed. When both methods used varied answers, twin training gained five pairs over regular training at seed 41 and eight at seed 42, then lost six at seed 43. Holding twin training fixed, varied SQL changed the pair count by +10, +8 and −1. The seeds share one quiz.

| Condition | Correct pairs / 24 | Correct questions / 48 | Executable wrong | Invalid SQL |
| --- | ---: | ---: | ---: | ---: |
| base | 2 | 23 | 15 | 10 |
| uniform-vanilla-41 | 12 | 24 | 0 | 24 |
| uniform-paired-41 | 0 | 0 | 0 | 48 |
| varied-vanilla-41 | 5 | 24 | 11 | 13 |
| varied-paired-41 | 10 | 34 | 12 | 2 |
| uniform-vanilla-42 | 12 | 24 | 0 | 24 |
| uniform-paired-42 | 0 | 0 | 0 | 48 |
| varied-vanilla-42 | 0 | 14 | 2 | 32 |
| varied-paired-42 | 8 | 28 | 8 | 12 |
| uniform-vanilla-43 | 8 | 16 | 0 | 32 |
| uniform-paired-43 | 1 | 13 | 3 | 32 |
| varied-vanilla-43 | 6 | 20 | 22 | 6 |
| varied-paired-43 | 0 | 24 | 5 | 19 |

The two test layouts exposed different weaknesses. Every pair the uniform regular models solved used separate web and shop sales tables. Those models missed all 12 pairs on the layout with price cards and invoices. The varied twin models solved eight price-card pairs at each of seeds 41 and 42. At seed 43, the varied twin model got every item-only amount right and every whole-purchase amount wrong.

In one mixed fixture, chalk sticks accounted for $94.41, and the full invoices containing them totaled $150.39. The varied twin model trained at seed 41 solved both questions on all four fixtures. The corresponding regular model missed at least one. The [per-question reports and raw outputs](results/) record all examples and failures. The [pair transitions](results/comparison.json) show which pairs each change gained and lost. Every model attempted SQL on all 48 questions.

All 12 models finished eight updates. Both training methods saw 11,574 supervised tokens with uniform SQL and 12,354 with varied SQL, a 6.7% difference between styles. The job occupied one H200 for 3,556 seconds, giving an estimated $4.94 at $5 per hour. The [job record](results/job-status.json), compressed logs, configs and training states are private. This is a research comparison. The general regression check and a release decision remain open.

All 16 project tests passed on native macOS and native Linux. The four spending-generator tests and Ruff passed in the Halo image. The Halo conventions suite had 765 passes, four skips and the same GPT-OSS routing failure previously reproduced on the unmodified upstream revision.

## Modal CPU practice check

Run `modal run -m competition.glimmer_repair.modal_practice` from the checkout root using an authenticated Modal 1.7.0 client. One ephemeral CPU worker rebuilds the 72 practice pairs and checks the proposed same-style answers against the original reference in 576 query executions across the practice databases. The function returns the counts and releases the temporary databases when it finishes. The function requests one CPU, 512 MiB of memory, a 120-second execution timeout and zero retries.
