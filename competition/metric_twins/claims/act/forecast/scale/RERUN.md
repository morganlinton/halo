# Reproducing the selected Glimmer result

The headline evaluates a saved adapter. Three H200 comparisons reproduced both action traces byte for byte. Independent training has only been checked through step 20 of 234. The original fit cost $4.65022083 on Modal. The available GPU balances cannot cover that fit. Search and teacher credits cannot pay for an H200.

## What changed at step three?

The [original trainer history](results/plan1-503/trainer_state.json) has full precision. The [repeat](results/fit-prefix.json) retained console precision. Run `python -m competition.metric_twins.claims.act.forecast.scale.drift` to locate the first observable differences.

| Quantity | Original | Repeat | First visible difference |
| --- | ---: | ---: | ---: |
| Loss | 0.2860691249370575 | 0.2869 | 3 |
| Gradient norm | 8.1875 | 8.312 | 3 |
| Mean token accuracy | 0.9863013698630136 | 0.9817 | 6 |

The input file digest, seed, normalized YAML, displayed learning rates and cumulative token counts matched. The logged learning rate was zero on the first step and 0.0001 on the second. Step three is the first loss after a logged nonzero update. Small numerical differences in that update could affect it. Matching printed values earlier cannot establish equal tensors or identical batch contents. Rounding alone cannot explain the step-three loss gap.

**The root cause is unresolved.** Neither trace preserves per-step batch IDs, RNG states, gradients, optimizer buffers or post-update weights. No evidence identifies a particular kernel. To isolate the first difference, repeat twice on the same host, record driver and library versions, hash ordered inputs, initial LoRA weights, gradients and updated weights for steps one through three, and compare full-precision metrics. Different batch hashes point to sampling or tokenization. Equal inputs and different initial weights point to initialization. With both equal, compare forward outputs, gradients and optimizer updates in order. Record any deterministic-kernel experiment separately because it changes execution.

## Judge commands

Use one H200 and the public image below. Start in the entry checkout. Prestage the pinned base model or allow its public download. Use fresh writable output directories outside the checkout. The [portable recipe](selected.yaml) pins Meta revision 1297fd7dfeac4598948a5d15886968435c81c2b7. The wrapper generates actual paths, uses the upstream Halo trainer and checks the data digest. No Linkup or Nebius calls are needed.

```text
public.ecr.aws/whitecircle/halo@sha256:aaeab65bf047504335f83964f88e41575e0d7d4b7e3562392b68f297701425c5
```

For the saved comparison mount adapter_config.json, adapter_model.safetensors and weights.sha256 at /tmp/selected. The weights remain private. Compare the digest and adapter configuration with the recorded files before loading. The evaluator hashes the weights before loading them. Budget up to the observed 42 minutes plus download and setup time.

```sh
set -eu
d=competition/metric_twins/claims/act/forecast/scale
m=competition.metric_twins.claims.act.forecast
export PYTHONPATH="$PWD" PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
cmp "$d/results/plan1-503/weights.sha256" /tmp/selected/weights.sha256
cmp "$d/results/plan1-503/adapter_config.json" /tmp/selected/adapter_config.json
bash "$d/compare.sh" /tmp/repair-eval /tmp/selected
gzip -dc "$d/results/base/final.jsonl.gz" | cmp - /tmp/repair-eval/base/actions.jsonl
gzip -dc "$d/results/plan1-503/final.jsonl.gz" | cmp - /tmp/repair-eval/trained/actions.jsonl
```

Both comparisons should exit zero for an exact replay. If one differs, retain both action files and compare the totals in each scores.json. The expected whole-pair totals are 0 and 40. Wrong finishes are 0 and 443. Original Glimmer timed out on all 1,432 installations.

For independent training, run the following in the same environment. It creates 4,212 rows, trains one epoch with seed 503 and evaluates the new weights. Keep the new scores and digest separate even if the totals match. Report both whole pairs and wrong finishes. The optional prefix monitor in the [recipe notes](README.md) deliberately stops early and exits nonzero on drift.

```sh
python -m "$m.scale.run" fit /tmp/repair-fit plan 503
bash "$d/compare.sh" /tmp/refit-eval /tmp/repair-fit/plan-503
```

For upstream db5cca3f2, export the entry tools first as described in the recipe notes. Point PYTHONPATH and METRIC_TWINS_ROOT at that export and run from upstream so its Halo trainer and templates are used. Use the exported path for the comparison script. Training preparation, launch configuration and saved CPU replay passed there. Full upstream GPU execution remains unverified.

For an offline audit from the entry checkout, use the commands below. These read saved actions and require no adapter or network. The full replay includes the exploratory controls. The private audit checks all manifest points against archived study summaries, selected brief figures and the credit arithmetic. It needs the full entry checkout including the earlier studies. It does not contact billing services or repeat historical model inference.

```sh
python -m competition.metric_twins.claims.act.forecast.replay_studies --all
python -m competition.metric_twins.claims.act.forecast.private_audit
```

## Incomplete fresh evaluation

The separate 380-second Modal job expired during the selected writer rollout. All 561 saved actions reproduced their feedback. Only 54 of 128 episodes finished. No full fresh writer score or end-to-end retry score is reported. The complete first-turn diagnostic reused 32 requests across four installations and a scripted controller. It cannot substitute for that missing result.

For a new attempt pre-cache the model, mount prediction adapters 503, 547 and 593 in their plan-SEED directories under /tmp/weights, allow a longer timeout and use a fresh directory. The generator checks the three recorded digests. It scores only a complete rollout.

```sh
python -m "$m.scale.fresh" --generate /tmp/weights --out /tmp/new-fresh
```
