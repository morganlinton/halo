# Does pairing the same question across price representations help?

The [column trial](../columns/README.md) exposed a recurring error. Glimmer often counted each line once even when several units sold. Here each sale appears twice. One database records the full line charge. The other records a price per unit. Both include quantity. The same question has the same numeric answer and needs different arithmetic.

## Decision recorded before inference

Train three Halo LoRA adapters per seed (41, 42, 43). All see the same 384 question, schema and answer triples from 96 synthetic scenarios. Ordinary training sees individual examples. Scope twins change the question on one database. Unit twins keep the wording and change the database. Both paired arms see 192 conversations. Evaluation asks each question alone.

Use the frozen 64-question development set. Compare mean correct pairs out of 32, report every seed, and separate the two layouts. Count runnable wrong answers and invalid queries separately. The main contrast is unit twins minus ordinary training. Scope twins control for the two-turn format. These are exploratory results on eight reused cases.

Advance a method for independent validation only if it beats original Glimmer on mean pairs, solves at least one pair on each layout in at least two seeds, and reduces mean runnable wrong answers without reducing mean single accuracy. Among qualifying methods prefer the highest mean pair score, then fewer invalid queries, then ordinary training on a tie. Use the first scheduled seed for a representative checkpoint and report all seeds. If none qualifies, keep the current candidate and diagnose the failures. No test inference during selection.

## Reproduce the development study

Use the pinned Glimmer tokenizer and the Modal SDK in their respective environments. Choose a new volume for another run. The launch loop incurs GPU charges. The private volume retains adapter weights. The collector retrieves predictions and training records. Run the scorer on Linux with SQLite 3.45.1. To replay archived predictions, copy the seed directories to a scratch folder, omitting generated scores, and run the last command.

```bash
export GLIMMER_REPAIR_STUDY=/tmp/units-study
export GLIMMER_REPAIR_DESIGN=units
export GLIMMER_REPAIR_VOLUME=glimmer-repair-units-results
python -m competition.glimmer_repair.units.prepare "$GLIMMER_REPAIR_STUDY"
for seed in 41 42 43; do
  modal run -d competition/glimmer_repair/paraphrases/modal_pilot.py::pilot --seed "$seed"
  python -m competition.glimmer_repair.columns.collect /tmp/units-results "$seed" --units
done
python -m competition.glimmer_repair.units.score /tmp/units-results --dev "$GLIMMER_REPAIR_STUDY/dev"
```

## Independent validation

The separate validation set has 24 shopping scenarios. Each has four wordings, two scopes and four fixture stores. Two table designs each have a unit-price and a line-total version. Each of the four layouts contributes 24 pairs. The shared scorer reads a duplicate named `test.jsonl` inside the validation directory. The final quiz lives elsewhere.

Generate with `python -m competition.glimmer_repair.units.validation /tmp/transfer`. Give only its prompts to the pinned Glimmer predictor. For each model, score its predictions with `python -m competition.glimmer_repair.units.validation /tmp/transfer --predictions /tmp/base.jsonl > /tmp/base-score.json`, substituting the model name. Compare with `python -m competition.glimmer_repair.units.transfer /tmp/transfer /tmp base vanilla paired`.

Intervals resample the same 24 scenarios with replacement 10,000 times, keeping both models and all wordings together. They describe variation across these synthetic scenarios. They do not account for training randomness or establish transfer to arbitrary databases.
