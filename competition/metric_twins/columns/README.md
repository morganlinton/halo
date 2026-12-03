# Choosing columns on unfamiliar receipts

Each store supports four questions. Ask for one item or the complete purchases containing it, then ask both again at advertised prices. The two prices agree in the simplest store. Discounts separate them in the mixed and date-boundary stores. The fourth store checks an empty result. Some schemas supply a line total. Others require multiplying quantity by unit price across tables. A line ID links one row, while a purchase ID groups the basket.

We use 48 scenarios, two layouts per scenario, two price bases and two scopes. The generator checks all 384 SQL answers against independent Python totals on four fixtures each. Both arms see the same answers. Ordinary training sees 384 single conversations. Twin training sees 192 conversations pairing item and whole questions at the same price basis. The two arms use 120,404 and 120,212 input-plus-answer tokens.

## Comparison fixed before inference

Use Halo on one Modal H200 per seed, with seeds 41, 42 and 43. Evaluate original Glimmer and both adapters independently on the unchanged 64 development prompts. The primary comparison is paired minus ordinary correct pairs out of 32, by seed and averaged. Also report runnable SQL, missing names, wrong numbers, item and whole scores, layout differences and consistency across wording.

Compare descriptively with the previous rotating-layout arms. The new data changes wording, layouts and price supervision together. The development quiz measures transfer to spending questions. It has no dedicated advertised-price slice. Its eight scenarios share two layouts. Keep the separate final quiz sealed and the existing candidate unchanged during tuning.

## Reproduction

Run from the repository root with the pinned tokenizer available. Preparation accepts an optional local tokenizer directory through `--snapshot`. Each Modal launch incurs charges. Set a fresh private volume name when repeating the experiment.

```bash
export METRIC_TWINS_STUDY=/tmp/column-study
export METRIC_TWINS_DESIGN=columns
export METRIC_TWINS_VOLUME=metric-twins-columns-results
python -m competition.metric_twins.columns.prepare "$METRIC_TWINS_STUDY"
python -m unittest competition.metric_twins.columns.test_columns
for seed in 41 42 43; do
  modal run -d competition/metric_twins/paraphrases/modal_pilot.py::pilot --seed "$seed"
done
```
