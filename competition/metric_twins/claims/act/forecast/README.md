# Can Glimmer predict the answer before it sees the bug?

## Frozen protocol

Every task starts with passing but weak tests. No prompt gives the expected output. The model can write a string prediction on its first probe. It then sees both implementations run, marks mismatches, edits, probes again and checks before stopping. Nothing forces that sequence, corrects a guess or blocks a false stop. A wrong prediction stays visible in history.

Both arms learn from the same nine requirements, four installations each and 180 decisions. Seven requests reuse Nebius GLM practice prose. Two locally written requests reverse a normalization rule. Both arms learn the same comparison marks and edits without worked examples. Only predict writes the expected string on its first probe and sees that prediction in history. The control skips that string. Require formatted token totals within 5%. Use three new paired seeds, 137, 181 and 223, alternating order. Train ten Halo LoRA updates per fit. Decode greedily with seven actions, 48 tokens per action and batches of 16. Evaluate original Glimmer with adapters disabled.

The primary comparison counts verified finishes on the familiar 64 no-example installations. Require a gain in at least two seeds, a positive pooled gain and no increase in pooled false stops. Report separately whether predict exceeds the historical direct total of 131/192 and comparison total of 117/192. Those are descriptive thresholds. The earlier runs used different training, seeds, prompt and batching. The familiar quiz is development data.

Fresh diagnostics include 32 reversals, 16 deletion cases and the same 32 reversals with probe feedback withheld. Count both directions solved while editing exactly the necessary tools. Two reversal contexts use multi-character tokens. Deletion is absent from training. Predictions must precede observation. A supported finish requires a correct forecast, a final visible probe matching it on both tools, an explicit 00 CHECK, DONE and independent correctness. This measures an observable sequence. It cannot establish internal reasoning. The control can earn full verified credit without forecasting. Report all failures and seeds. Do not treat correlated variants as independent samples.

## Reproduce

Use the [pinned Halo image and Glimmer revision](../evidence/README.md) on one H200. The recipe reads only repository sources and public weights. Use an unused output directory outside the checkout. Each command below runs from the repository root.

```sh
m=competition.metric_twins.claims.act.forecast
out=$(mktemp -d)/study
python -m "$m.run" "$out" && python -m "$m.score" --root "$out" --record
```

The run writes adapters, configs, training hashes and raw actions. Scoring replays every action and independently executes the restricted Python repairs on private inputs. The job wrapper only provides Modal resources and periodic volume commits.
