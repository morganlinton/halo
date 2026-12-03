# Does changing the database layout help Glimmer read unfamiliar tables?

For each of seeds 41, 42 and 43, compare four Halo adapters on the same 64 development questions. Each gets 384 answers. Ordinary training sees each answer independently. Twin training sees both meanings in one conversation. Evaluation always asks one question at a time.

Both training sets use the same 12 schemas equally often. Fixed repeats one layout four times per shopping scenario. Rotate shows the same scenario once in each of four layouts. This also changes the number of distinct examples. Comparisons with the earlier wording pilot are descriptive because the SQL targets and scenarios changed too.

The primary score is correct pairs out of 32, averaged across seeds. Report each seed, both layout conditions, original Glimmer, runnable SQL, item and whole scores, and cases correct under every wording. Compare paired minus ordinary within each condition and rotate minus fixed within each training method. The eight underlying cases share two layouts, so the 32 pairs are dependent. Treat gains as exploratory. Do not promote a model on one seed or use the sealed final quiz for selection.

## Reproduction

From the repository root, use the pinned Glimmer tokenizer or pass its local directory with `--snapshot`. Preparation reconstructs the development quiz, checks the hashes, and verifies each SQL answer against four databases. It never builds the final quiz. The shared scorer calls its input file `test.jsonl` even for development. It checks that the file equals the sealed development data.

```bash
export METRIC_TWINS_STUDY=/tmp/metric-twins-layout
export METRIC_TWINS_DESIGN=layout
python -m competition.metric_twins.schema_practice.prepare "$METRIC_TWINS_STUDY"
python -m unittest competition.metric_twins.schema_practice.test_layout
```

Each launch below incurs Modal charges. Use a fresh private results volume for a rerun if the seed directories already exist. The launcher refuses to overwrite a seed. It mounts only the pinned Halo source, two scripts, four training files and the shuffled development prompts. Each H200 trains four adapters and evaluates them alongside original Glimmer.

```bash
for seed in 41 42 43; do
  modal run -d competition/metric_twins/paraphrases/modal_pilot.py::pilot --seed "$seed"
done
```

For CPU replay, copy each saved seed directory to a fresh temporary results directory, omitting its generated scores. Keep the five prediction files and training counts. Use Linux with SQLite 3.45.1 for matching query limits.

```bash
out=$(mktemp -d)
for seed in 41 42 43; do
  src=competition/metric_twins/schema_practice/results/seed-$seed
  mkdir "$out/seed-$seed"
  cp "$src"/*.jsonl "$src/training-counts.json" "$out/seed-$seed/"
  python -m competition.metric_twins.schema_practice.score "$METRIC_TWINS_STUDY/dev" "$out/seed-$seed" "$seed"
done
python -m competition.metric_twins.schema_practice.compare "$out"
```

Each answer must work on every fixture. For invalid SQL, the diagnostic replays the first fixture to distinguish missing columns and tables. It preserves the original score. A wrong number and SQL that fails to run have different consequences for a person using the answer.
