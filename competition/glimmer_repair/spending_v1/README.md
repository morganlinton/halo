# Spending comparison v1

Can Qwen distinguish spending on a product from spending on every item in a purchase that includes it? This experiment uses synthetic stores generated specifically for that question. The earlier boots quiz remains a diagnostic example.

## A training pair

- In January 1990, what was spent on mugs alone?
- In January 1990, what was spent on everything in purchases containing mugs?

In the first training store's coincident fixture, both answers are $35.32. In its mixed fixture, mugs account for $236.35 and the complete purchases total $420.60. The training target is a SQL query returning integer cents. A purchase without the target product contributes zero, even if the customer bought the target in a different purchase.

## Data and checks

| Partition | Pairs | Questions | Schema layouts | Wording families |
| --- | ---: | ---: | ---: | ---: |
| Training | 72 | 144 | 2 | 4 |
| Development | 8 | 16 | 1 | 2 |
| Reserved quiz | 24 | 48 | 2 | 3 |

Each store contributes one pair and four SQLite fixtures. One fixture makes both answers agree. A mixed basket and a month-boundary fixture separate the answers. Another fixture has no qualifying purchase. The builder compares each gold query against totals computed from the original Python records. Products, calendars, schemas and wording families are disjoint across partitions. The 24 quiz pairs reuse three wording families across two layouts, which limits conclusions about other kinds of retail databases.

The regular training file contains 144 single-question conversations in shuffled order. The paired file contains the same 144 prompt-and-answer turns in 72 conversations with randomized twin order. Halo's CPU preprocessing measured 36,148 input tokens and 12,416 supervised tokens per arm, including the assistant delimiters that Halo supervises. The supervised token counts also matched for every token ID. The longest paired conversation used 510 of 1,024 available tokens. [Packing measurements](packed-budget.json)

## Frozen comparison plan

1. Use the pinned Qwen3-4B-Instruct-2507 base and the project's LoRA recipe. Train one epoch on each arm, using one GPU, batch size one and five packed examples per optimizer update, including the final partial update. Regular training packs into 37 examples and paired training into 36, giving eight planned updates each. Record actual steps, tokens and losses from each run.
2. Use three matched training seeds, 41, 42 and 43. For each pair of runs use the same training seed and data seed, the same GPU type, and fresh output directories. Keep the corpus fixed for all runs. Use development data to check the pipeline. Freeze any tuning choices before opening the reserved quiz.
3. Once the models are fixed, score the original base and each adapter on the reserved quiz with the same GPU, prompt, greedy decoding, 256-token output limit and inference seed 41. Give each question its own conversation. Award a pair a point only when both questions return the correct amount on all four fixtures.
4. Report all scores out of 24 pairs, each seed's paired-minus-regular difference, and how many pairs switched in either direction. Also report single-question accuracy and counts of executable wrong results, invalid SQL and false clarifications. Compare against the base to distinguish a general training gain from a gain specific to pairing. This comparison measures presenting twins together in a conversation, including the context available on the second turn.

The [fingerprints](fingerprints.json) fix both training exports, the split questions and reference SQL, and the logical contents of the fixtures. The quiz is reserved by protocol. The files are readable for reproducibility. Gold-SQL fixture validation runs during generation without model inference.

## Competition judging checks (December 2, before final training or quiz inference)

Keep the seed-41 comparison above as the primary experiment. For the judges' reproducibility check, run the same scoring command on the base and the submitted checkpoint with evaluation seeds 41, 42 and 43, holding the prompt, GPU and greedy decoding fixed. Save every score and prediction. Greedy decoding can give identical outputs on all three runs. These reruns are separate from the three training seeds.

The reserved corpus is fingerprinted. The judges also score independently created questions, screen for exact and near duplicates, and check instruction following, knowledge, math and tool use. Before release, audit overlap beyond exact wording and check for regressions against the original base. A gain on the reserved spending quiz covers only the task and layouts it measures. Keep the full dataset, recipe, seed and training command so the judges can retrain a finalist. [Post-training judging guide](https://whitecircle.notion.site/p/Post-training-426c3dbe9790812fb3bdc4af48a98549)

## Rebuild or verify

From the checkout root, use Python 3.12. The first two commands use the standard library. The recipe builder also needs the pinned model's tokenizer and the baseline environment described in the [project instructions](../README.md).

```bash
D=$(mktemp -d)
python3.12 -m competition.glimmer_repair.spending "$D/corpus"
python3.12 -m competition.glimmer_repair.spending --verify "$D/corpus"
python3.12 -m competition.glimmer_repair.prepare "$D/corpus" "$D/recipes" --gradient-accumulation-steps 5
```

The builder rejects a corpus that differs from the checked-in fingerprints. Train from either `$D/recipes/vanilla.yaml` or `$D/recipes/paired.yaml` on the GPU host where those paths resolve. Each config reads only its training JSONL. Build the configs on that host, or update the absolute input and output paths when staging a cloud job. Use `--split dev` with the existing inference command during development.
