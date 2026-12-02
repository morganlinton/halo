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
python3 -m competition.metric_twins.spending /tmp/spending
python3 -m competition.metric_twins.muse.prepare /tmp/spending /tmp/muse-inputs
python3 -m competition.metric_twins.muse.train paired 41 /tmp/muse-inputs /tmp/paired-41
python3 -m competition.metric_twins.muse.score /tmp/spending /tmp/base-score --split test --seed 41
```

The seed-41 paired adapter is the designated entry checkpoint for the additional judging reruns. Repeat inference with seeds 42 and 43 on it and the original base after the primary comparisons. Save all predictions, even when greedy decoding gives identical SQL.
