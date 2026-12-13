# Does changing the database layout help Glimmer read unfamiliar tables?

For each of seeds 41, 42 and 43, compare four Halo adapters on the same 64 development questions. Each gets 384 answers. Ordinary training sees each answer independently. Twin training sees both meanings in one conversation. Evaluation always asks one question at a time.

Both training sets use the same 12 schemas equally often. Fixed repeats one layout four times per shopping scenario. Rotate shows the same scenario once in each of four layouts. This also changes the number of distinct examples. Comparisons with the earlier wording pilot are descriptive because the SQL targets and scenarios changed too.

The primary score is correct pairs out of 32, averaged across seeds. Report each seed, both layout conditions, original Glimmer, runnable SQL, item and whole scores, and cases correct under every wording. Compare paired minus ordinary within each condition and rotate minus fixed within each training method. The eight underlying cases share two layouts, so the 32 pairs are dependent. Treat gains as exploratory. Do not promote a model on one seed or use the sealed final quiz for selection.

## What happened

Rotating layouts improved the mean pair count by about 4.67 out of 32 for each training method. Both methods regressed with seed 42. On rotating layouts ordinary training averaged 11 pairs and twins averaged 10. The paired advantage was zero, minus eight and plus five. Pairing solved more cases across every wording on average, but its advantage on the primary measure did not repeat.

| Run | Pairs / 32 | All wordings / 8 | Item / 32 | Whole / 32 | Runnable / 64 | Ledger pairs / 16 | Quantity pairs / 16 |
|---|---:|---:|---:|---:|---:|---:|---:|
| base | 7 | 0 | 25 | 7 | 64 | 5 | 2 |
| fixed-paired-41 | 0 | 0 | 0 | 0 | 32 | 0 | 0 |
| fixed-vanilla-41 | 2 | 0 | 21 | 6 | 39 | 2 | 0 |
| rotate-paired-41 | 14 | 3 | 20 | 15 | 48 | 14 | 0 |
| rotate-vanilla-41 | 14 | 2 | 25 | 14 | 52 | 14 | 0 |
| fixed-paired-42 | 7 | 0 | 16 | 7 | 36 | 7 | 0 |
| fixed-vanilla-42 | 9 | 0 | 16 | 10 | 31 | 9 | 0 |
| rotate-paired-42 | 0 | 0 | 12 | 0 | 43 | 0 | 0 |
| rotate-vanilla-42 | 8 | 0 | 16 | 8 | 32 | 8 | 0 |
| fixed-paired-43 | 9 | 0 | 30 | 9 | 62 | 9 | 0 |
| fixed-vanilla-43 | 8 | 0 | 22 | 8 | 64 | 8 | 0 |
| rotate-paired-43 | 16 | 3 | 30 | 16 | 63 | 15 | 1 |
| rotate-vanilla-43 | 11 | 0 | 32 | 11 | 64 | 11 | 0 |

All adapters took 22 Halo steps and saw 36,640 supervised tokens. The original model scored identically in each job. Each pair requires both questions to pass four fixtures. The last two columns split those pairs by database layout. Almost every gain came from the ledger. Even the best rotating twin solved only one quantity pair. The evaluation does not measure a model's confidence.

Seed 42 illustrates two distinct failures. The rotating twin referenced missing columns on 21 questions. On 12 of the 16 whole-purchase questions in the quantity layout it produced exactly the item-only totals across every fixture. These are observed outputs. They cannot tell us why that training order produced those errors.

For a demonstration, select scenario 1, wording 4, mixed store, seed 43 and rotate. Lids cost $118.75. The receipts containing them total $250.20. Original Glimmer and the ordinary adapter return $118.75 for the second question. The twin gets $250.20. Switch to seed 42 to show why a single example is insufficient.

Across all four apps, Modal recorded about $9.95 in metered usage, including the interrupted attempt. Their combined elapsed time was 109 minutes 48 seconds. The [run record](results/runs.json) includes a stopped seed 42 download and its successful retry. The [summary](results/summary.json) includes every completed run. Each seed directory contains the predictions, scores, error counts, configs, compressed training logs and trainer states. The earlier release candidate remains unchanged.

## Reproduction

From the repository root, use the pinned Glimmer tokenizer or pass its local directory with `--snapshot`. Preparation reconstructs the development quiz, checks the hashes, and verifies each SQL answer against four databases. It never builds the final quiz. The shared scorer calls its input file `test.jsonl` even for development. It checks that the file equals the sealed development data.

```bash
export GLIMMER_REPAIR_STUDY=/tmp/glimmer-repair-layout
export GLIMMER_REPAIR_DESIGN=layout
python -m competition.glimmer_repair.schema_practice.prepare "$GLIMMER_REPAIR_STUDY"
python -m unittest competition.glimmer_repair.schema_practice.test_layout
```

Each launch below incurs Modal charges. Set `GLIMMER_REPAIR_VOLUME` to a fresh private volume name for a rerun if the seed directories already exist. The launcher refuses to overwrite a seed. It mounts only the pinned Halo source, two scripts, four training files and the shuffled development prompts. Each H200 trains four adapters and evaluates them alongside original Glimmer.

```bash
for seed in 41 42 43; do
  modal run -d competition/glimmer_repair/paraphrases/modal_pilot.py::pilot --seed "$seed"
done
```

For CPU replay, copy each saved seed directory to a fresh temporary results directory, omitting its generated scores. Keep the five prediction files and training counts. Use Linux with SQLite 3.45.1 for matching query limits.

```bash
out=$(mktemp -d)
for seed in 41 42 43; do
  src=competition/glimmer_repair/schema_practice/results/seed-$seed
  mkdir "$out/seed-$seed"
  cp "$src"/*.jsonl "$src/training-counts.json" "$out/seed-$seed/"
  python -m competition.glimmer_repair.schema_practice.score "$GLIMMER_REPAIR_STUDY/dev" "$out/seed-$seed" "$seed"
done
python -m competition.glimmer_repair.schema_practice.compare "$out"
```

Each answer must work on every fixture. For invalid SQL, the diagnostic replays the first fixture to distinguish missing columns and tables. It preserves the original score. A wrong number and SQL that fails to run have different consequences for a person using the answer.


## Inspect the receipts

After replay, run the following command and open the resulting local HTML file. Select a scenario, change its wording and switch between stores to see when a wrong query happens to give the right number. Each displayed amount comes from replaying the saved SQL. The pass label covers all four stores.

```bash
python -m competition.glimmer_repair.schema_practice.explore "$GLIMMER_REPAIR_STUDY/dev" "$out" "$out/receipts.html"
```
