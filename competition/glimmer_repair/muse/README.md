# Glimmer spending comparison

The December 2 Halo release added Meta's Muse Glimmer 30B. We switched to its official LoRA recipe on the Meta post-training track and kept the spending quiz fixed. The earlier Qwen results are practice runs on a different model.

Both training groups see the same 144 questions with the same correct SQL. Regular training presents one question per conversation. Twin training presents both questions about a store together, with a correct answer after each question. For example, a receipt with $15 of boots and $7 of socks contributes $15 to boot sales and $22 to spending on receipts containing boots.

## Comparison fixed before quiz inference

Use Halo commit `db5cca3f2f529557a50dc9c76d116469dfbbdb32` and Glimmer revision `1297fd7dfeac4598948a5d15886968435c81c2b7`. Use one H200. Train each arm for one epoch at seeds 41, 42 and 43, with a fresh adapter per run. The regular arm accumulates 18 conversations per update and the paired arm accumulates nine. Both take eight updates with the official language-projection LoRA settings, no packing, a 1,024-token context and completion-only training on all answers.

Repeat the official system message before each question in both arms. It renders identically to Glimmer's default instructions. Including the beginning-of-sequence marker per conversation gives 39,912 tokens for regular training and 39,840 for paired training. The 72-token difference is one marker per additional conversation. The longest example takes 563 tokens.

After training, give the original Glimmer and all six adapters the same 48 questions in separate conversations. Use greedy decoding, seed 41, batches of four, a 256-token answer limit and Glimmer's final-answer recipient prefix. Score each pair only if both answers work on all four databases. Report each seed and count pairs that switch in either direction. The quiz covers two schema layouts and three wording families. It has no ambiguous questions or confidence ratings.

## Reproduction

Run from the checkout root in the Halo Hopper image. The first two commands create the data under a new output directory. Use either arm and any of the three training seeds above. The score command takes `--adapter /tmp/paired-41/checkpoint-8` to score a trained adapter.

```bash
python3 -m competition.glimmer_repair.spending /tmp/spending
python3 -m competition.glimmer_repair.muse.prepare /tmp/spending /tmp/muse-inputs
python3 -m competition.glimmer_repair.muse.train paired 41 /tmp/muse-inputs /tmp/paired-41
python3 -m competition.glimmer_repair.muse.score /tmp/spending /tmp/base-score --split test --seed 41
```

The seed-41 paired adapter is the designated entry checkpoint for the additional judging reruns. Repeat inference with seeds 42 and 43 on it and the original base after the primary comparisons. Save all predictions, even when greedy decoding gives identical SQL.

## Held-out results

Original Glimmer solved 13 of 24 pairs. Paired training lost four pairs to regular training at each of seeds 41 and 42. Both arms scored zero at seed 43. No seed produced a pair that only the twin-trained model solved.

| Model | Training seed | Correct pairs / 24 | Correct answers / 48 | Executable wrong answers | Invalid SQL |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original Glimmer | — | 13 | 36 | 12 | 0 |
| Regular | 41 | 4 | 15 | 13 | 20 |
| Twins | 41 | 0 | 0 | 0 | 48 |
| Regular | 42 | 4 | 10 | 11 | 27 |
| Twins | 42 | 0 | 0 | 6 | 42 |
| Regular | 43 | 0 | 0 | 10 | 38 |
| Twins | 43 | 0 | 0 | 5 | 43 |

Every model attempted SQL on all 48 answerable questions. No model asked for clarification. Each correct or executable wrong answer counts toward the valid SQL rate. The [machine-readable comparison](results/comparison.json) contains exact denominators, changes by pair, trainer counters and repeat scores.

On the first quiz question, the mixed January 2030 database contained $404.82 of platters. Original Glimmer returned $404.82. The regular seed-41 adapter summed every journal entry and returned $930.96. The paired adapter used an ambiguous join column and SQLite rejected the query. The prompt specified the schema and the requested unit of integer cents.

All 144 training targets began with `WITH period AS`. Both seed-41 adapters used that opening on every quiz question. Original Glimmer used it zero times. This suggests the models learned a repeated SQL form that transferred poorly to unfamiliar tables. The experiment cannot isolate the cause. Future changes need a new held-out quiz.

The base and seed-41 paired adapter produced byte-identical predictions on inference seeds 41, 42 and 43. All six training runs logged eight updates and 11,284 supervised answer tokens. The first smoke job stopped before training because the launcher put its config in the checkpoint directory. Moving the config beside that directory fixed the error. The second smoke job saved and reloaded a checkpoint and solved the dev pair. Its single warm-up step used a learning rate of zero.

The [job records](results/jobs.json) total 2,128 H200 running seconds across both smoke attempts and the comparison. At $5 per hour the estimated compute charge is $2.96. The checkpoints are held in the participant's private Hugging Face bucket; the results directory contains logs, predictions, configs and scores.

All 15 project tests passed on native macOS and native ARM Linux. Ruff passed in the Hopper image. The full Halo conventions suite in that image on Docker Desktop had 765 passes, four skips and one GPT-OSS routing failure. The same failure reproduced on the unmodified December 2 Halo base. The emulated x86 image on macOS could not install the SQLite worker's seccomp filter. The scores reported here used the native macOS sandbox.
