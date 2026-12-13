# Choosing columns on unfamiliar receipts

Each store supports four questions. Ask for one item or the complete purchases containing it, then ask both again at advertised prices. The two prices agree in the simplest store. Discounts separate them in the mixed and date-boundary stores. The fourth store checks an empty result. Some schemas supply a line total. Others require multiplying quantity by unit price across tables. A line ID links one row, while a purchase ID groups the basket.

We use 48 scenarios, two layouts per scenario, two price bases and two scopes. The generator checks all 384 SQL answers against independent Python totals on four fixtures each. Both arms see the same answers. Ordinary training sees 384 single conversations. Twin training sees 192 conversations pairing item and whole questions at the same price basis. The two arms use 120,404 and 120,212 input-plus-answer tokens.

## Comparison fixed before inference

Use Halo on one Modal H200 per seed, with seeds 41, 42 and 43. Evaluate original Glimmer and both adapters independently on the unchanged 64 development prompts. The primary comparison is paired minus ordinary correct pairs out of 32, by seed and averaged. Also report runnable SQL, missing names, wrong numbers, item and whole scores, layout differences and consistency across wording.

Compare descriptively with the previous rotating-layout arms. The new data changes wording, layouts and price supervision together. The development quiz measures transfer to spending questions. It has no dedicated advertised-price slice. Its eight scenarios share two layouts. Keep the separate final quiz sealed and the existing candidate unchanged during tuning.

## Results

Original Glimmer gave identical predictions in all three jobs. Each adapter saw 35,632 supervised tokens over 22 Halo updates. The previous controls reproduced exactly when rescored. Modal reported about $5.06 across the three H200 jobs.

| Seed | Method | Pairs / 32 | All wordings / 8 | Item / 32 | Whole / 32 | Runnable / 64 | Wrong numbers / 64 | Missing names / 64 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| All | Original | 7 | 0 | 25 | 7 | 64 | 32 | 0 |
| 41 | Regular | 11 | 0 | 16 | 23 | 51 | 12 | 13 |
| 41 | Twin | 12 | 0 | 12 | 16 | 54 | 26 | 10 |
| 42 | Regular | 14 | 2 | 14 | 16 | 64 | 34 | 0 |
| 42 | Twin | 12 | 0 | 12 | 16 | 64 | 36 | 0 |
| 43 | Regular | 16 | 4 | 16 | 16 | 58 | 26 | 6 |
| 43 | Twin | 11 | 0 | 16 | 11 | 64 | 37 | 0 |

Regular training averaged 13.67 pairs and twins averaged 11.67. The earlier rotating-layout averages were 11 and 10. Both new methods produced fewer missing-name errors than their earlier versions, but more queries ran and returned wrong results. The twin average was 33 wrong results per 64 questions, compared with 32 for original Glimmer. We did not measure confidence.

Every trained pair success came from the ledger layout. On the quantity layout the six adapters together returned 12 correct answers, 29 invalid queries and 151 runnable wrong answers across 192 attempts. In an exploratory follow-up, we compared each wrong answer against alternative totals on all four stores. Of the 151, 114 matched summing unit prices once per line, and 19 more matched doing that while answering the opposite scope. These are repeated observations on the same questions. Matching totals do not establish a model's internal reasoning.

For example, select scenario 2, wording 1, mixed store and seed 43 in the comparison page. The twin joins the quantity table but never uses its count. It returns $68.87 for clasps instead of $101.55. A useful next experiment would contrast extended line totals with unit prices times quantity while holding the underlying sales fixed.

See the [summary](results/summary.json), [diagnostic counts](results/scope.json) and [Modal runs](results/runs.json). Each seed directory includes all predictions, scores, Halo configs, trainer states and compressed logs. This development study leaves the release candidate unchanged.

## Reproduction

Run from the repository root with the pinned tokenizer available. Preparation accepts an optional local tokenizer directory through `--snapshot`. Each Modal launch incurs charges. Set a fresh private volume name when repeating the experiment.

```bash
export GLIMMER_REPAIR_STUDY=/tmp/column-study
export GLIMMER_REPAIR_DESIGN=columns
export GLIMMER_REPAIR_VOLUME=glimmer-repair-columns-results
python -m competition.glimmer_repair.columns.prepare "$GLIMMER_REPAIR_STUDY"
python -m unittest competition.glimmer_repair.columns.test_columns
for seed in 41 42 43; do
  modal run -d competition/glimmer_repair/paraphrases/modal_pilot.py::pilot --seed "$seed"
done
```

After each job completes, collect its evidence with the Modal SDK. Review and scan the files before sharing. Score on Linux with SQLite 3.45.1, which matches the earlier evaluation. For an offline replay, copy the prediction JSONL files and training counts from each saved seed directory into a fresh results directory and skip collection.

```bash
out=$(mktemp -d)
for seed in 41 42 43; do
  python -m competition.glimmer_repair.columns.collect "$out" "$seed"
  python -m competition.glimmer_repair.schema_practice.score "$GLIMMER_REPAIR_STUDY/dev" "$out/seed-$seed" "$seed" --columns
done
python -m competition.glimmer_repair.columns.compare "$out"
```

Generate two offline pages with the following commands. The first shows checked training examples. The second replays the actual model answers after scoring. Use the same SQLite environment as the scorer.

```bash
python -m competition.glimmer_repair.columns.sample "$GLIMMER_REPAIR_STUDY" "$out/practice.html"
python -m competition.glimmer_repair.schema_practice.explore "$GLIMMER_REPAIR_STUDY/dev" "$out" "$out/comparison.html" --columns
```

Recompute the exploratory error counts with `python -m competition.glimmer_repair.columns.scope "$GLIMMER_REPAIR_STUDY/dev" "$out"`.
