# Does changing how the correct SQL is written help Glimmer?

This comparison uses 72 new practice pairs, eight development pairs and a fresh quiz of 24 pairs. It holds out both quiz layouts, all three quiz wording families, quiz products and dates. Each pair has four synthetic databases. The generator checks the reference against Python totals and every replacement query against the reference on every practice fixture. The earlier quiz stays retired.

## Plan frozen before quiz inference

Train four groups on the same questions, fixtures and turn order. Two groups get the original uniform SQL pattern and two get varied correct SQL. Within each style, one group gets separate conversations and the other sees the two questions together. The varied answers rotate through a direct sum, a conditional sum, a grouped subquery and a named intermediate result. Whole-purchase answers use receipt membership, an existence check or a group filter. Each style occurs on both meanings and all three practice layouts.

Use the [pinned Glimmer 30B recipe](../muse/train.py) on one H200. Train each group from the same original model at seeds 41, 42 and 43, with eight optimizer updates, an effective batch of 18 questions and one epoch. The token count of the gold SQL can change across writing styles. Within each style the two methods see exactly the same answer tokens. Use the unchanged single-question prompt and greedy 256-token decoder for all 13 models, including original Glimmer.

Before training, freeze the [hashes of the questions, databases and training files](fingerprints.json). Finish all 12 adapters before opening the quiz. Give a pair a point when both answers work on all four fixtures. At each seed, compare paired versus regular training under varied SQL, and varied versus uniform SQL separately for each training method. Report all runs and the original Glimmer score. The 24 pairs repeat three wording families across two layouts.

## Reproduce

From the checkout root in the Halo image, use an empty output directory for each command that creates data or predictions.

```bash
python3 -m competition.metric_twins.spending_v2.data /tmp/spending-v2
python3 -m competition.metric_twins.spending_v2.prepare /tmp/spending-v2 /tmp/rendered-v2
python3 -m competition.metric_twins.muse.train paired 41 /tmp/rendered-v2/varied /tmp/varied-paired-41
python3 -m competition.metric_twins.muse.score /tmp/spending-v2 /tmp/base-score --split test
python3 -m competition.metric_twins.muse.score /tmp/spending-v2 /tmp/paired-score --split test --adapter /tmp/varied-paired-41/checkpoint-8
```

## One practice pair

In the January 2070 mixed-basket fixture, “Include only charges for covers” gives **$566.86**. “Include every charge on orders with covers” gives **$827.28**. Both questions ask for a sum. The second includes the other products on those purchases. The first varied answer filters to the product before summing. The second uses a correlated `EXISTS` check to include every line on each qualifying purchase. The model answers in SQL and the evaluator checks integer cents.

To rescore the saved predictions without a GPU, rebuild the corpus and run `python3 -m competition.metric_twins.spending_v2.report /tmp/spending-v2 <results-directory>` with Python 3.12 on native Linux or macOS. Each score file lists the databases where the query failed.
