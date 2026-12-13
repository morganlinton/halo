# Reproducing the selected Glimmer result

## Start here from a clean checkout

Use a full Git clone of the entry branch and run from its root. The duplicate-screening test rebuilds an index from commit `7229a27f`. ZIP exports and shallow clones can lack this history. If the Git check below fails in a shallow clone, fetch the full entry history before running the tests. Scoring the selected writer and replaying its review decisions use tracked files directly. Use Python 3.12 and PyYAML for the offline checks. The local tests also need pytest. The pinned Halo image below supplies the GPU dependencies. No external account, downloads or GPU are needed for saved-action replay once the checkout and Python dependencies are present.

```sh
python -m competition.glimmer_repair.claims.act.forecast.scale.thresholds --selected
python -m competition.glimmer_repair.claims.act.forecast.scale.risk
python -m competition.glimmer_repair.claims.act.forecast.private_audit
git cat-file -e 7229a27f^{commit}
python -m pytest --import-mode=importlib -q competition/glimmer_repair
```

Use importlib mode because these tests use relative imports in namespace packages. In the first command, compare `writer`, `review`, `retry`, `at_least_one` and `agreement` with the brief. The last two require one or both extra votes after retry. The command replays saved actions and checks every output against the archive. It does not generate new predictions. For the broader controls run the full replay below.

**The manifest GPU command evaluates the writer alone.** It cannot reproduce the reviewer table by itself. The public checkout includes actions, prompts and generation code. The [model repository](https://huggingface.co/morganlinton/muse-glimmer-30b-code-repair) contains the selected writer at the root and the two peer adapters under `reviewers/`. The [manifest](../../../../../submission.yaml) pins the release revisions. Stop before provisioning a GPU if the adapter files are unavailable. A new fit is an independent experiment and cannot stand in for the saved adapter.

The paired evaluation uses a saved adapter. Three H200 comparisons reproduced both action traces byte for byte. The original prefix check covered step 20 of 234. A later [full independent fit](https://huggingface.co/datasets/morganlinton/glimmer-code-repair-evaluation/blob/main/Replication.md) failed to recover the selected writer. Two deterministic fits matched each other on one H200 but did not recover the original weights. The original fit cost $4.65022083 on Modal. The balances below describe the original experiment. Search and teacher credits cannot pay for an H200.

### Historical cost estimate before the full refit

The original plan required a new seed-503 fit through step 234 followed by evaluation of **that new adapter**. The [job ledger](../provider_runs.json) records $4.65022083 for the Modal fit and $1.94066491 for its held-out evaluation ($6.59 combined, reusing saved base results). For a fresh paired comparison, the two Hugging Face H200 rehearsals ran 2,165 and 2,057 billed seconds. At the recorded $5/hour, that adds about $2.86–$3.01 to the fit, or **$7.51–$7.66** total before transfer, setup variation or retries. These are historical estimates. Fresh judge tickets and retraining additional voters would cost extra.

The remaining GPU credits ($0.31 Modal and $0.42 Hugging Face) were separate at that time. Neither covered the original fit. A shorter run would leave the final score unknown. The prefix monitor saved no resumable checkpoint. Use the full fit and comparison commands below on one H200. Keep the new training history, weight hash and both action logs. Report whole pairs, verified, wrong and unresolved alongside the original writer's 40/179 and 686/443/303. Different weights can still reproduce performance. To regenerate the voting experiment from scratch also fit seeds 547 and 593 and regenerate guided predictions. Only seed 503 ships as weights.

## What changed at step three?

The [original trainer history](results/plan1-503/trainer_state.json) has full precision. The [repeat](results/fit-prefix.json) retained console precision. Run `python -m competition.glimmer_repair.claims.act.forecast.scale.drift` to locate the first observable differences.

| Quantity | Original | Repeat | First visible difference |
| --- | ---: | ---: | ---: |
| Loss | 0.2860691249370575 | 0.2869 | 3 |
| Gradient norm | 8.1875 | 8.312 | 3 |
| Mean token accuracy | 0.9863013698630136 | 0.9817 | 6 |

The offline drift check now compares every recorded step. Loss and gradient norm differ on **all 18 steps from 3 through 20** at the precision retained by the repeat. Learning rates and both cumulative token counters show zero visible differences. This rules out a one-line rounding discrepancy. It cannot establish equal row order or predict the final score.

The input file digest, seed, normalized YAML, displayed learning rates and cumulative token counts matched. The logged learning rate was zero on the first step and 0.0001 on the second. Step three is the first loss after a logged nonzero update. Small numerical differences in that update could affect it. Matching printed values earlier cannot establish equal tensors or identical batch contents. Rounding alone cannot explain the step-three loss gap.

**The root cause is unresolved.** Neither trace preserves per-step batch IDs, RNG states, gradients, optimizer buffers or post-update weights. No evidence identifies a particular kernel. To isolate the first difference, repeat twice on the same host, record driver and library versions, hash ordered inputs, initial LoRA weights, gradients and updated weights for steps one through three, and compare full-precision metrics. Different batch hashes point to sampling or tokenization. Equal inputs and different initial weights point to initialization. With both equal, compare forward outputs, gradients and optimizer updates in order. Record any deterministic-kernel experiment separately because it changes execution.

## Judge commands

Use one H200 and the public image below. Start in the entry checkout. Prestage the pinned base model or allow its public download. Use fresh writable output directories outside the checkout. The [portable recipe](selected.yaml) pins Meta revision 1297fd7dfeac4598948a5d15886968435c81c2b7. The wrapper generates actual paths, uses the upstream Halo trainer and checks the data digest. No Linkup or Nebius calls are needed.

```text
public.ecr.aws/whitecircle/halo@sha256:aaeab65bf047504335f83964f88e41575e0d7d4b7e3562392b68f297701425c5
```

For the saved comparison, the manifest command downloads adapter_config.json, adapter_model.safetensors and weights.sha256 to /tmp/selected. To run the steps individually, start with a fresh /tmp/selected and use the download below. Compare the digest and adapter configuration with the recorded files before loading. The evaluator hashes the weights before loading them. Budget up to the observed 42 minutes plus download and setup time.

```sh
set -eu
d=competition/glimmer_repair/claims/act/forecast/scale
m=competition.glimmer_repair.claims.act.forecast
export PYTHONPATH="$PWD" PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
python -c "from huggingface_hub import snapshot_download as s; s('morganlinton/muse-glimmer-30b-code-repair', revision='6e2dd25e94f03e3a054fc144033c02b69287600a', local_dir='/tmp/selected', allow_patterns=['adapter_config.json', 'adapter_model.safetensors', 'weights.sha256'], token=False)"
cmp "$d/results/plan1-503/weights.sha256" /tmp/selected/weights.sha256
cmp "$d/results/plan1-503/adapter_config.json" /tmp/selected/adapter_config.json
bash "$d/compare.sh" /tmp/repair-eval /tmp/selected
gzip -dc "$d/results/base/final.jsonl.gz" | cmp - /tmp/repair-eval/base/actions.jsonl
gzip -dc "$d/results/plan1-503/final.jsonl.gz" | cmp - /tmp/repair-eval/trained/actions.jsonl
```

Both comparisons should exit zero for an exact replay. If one differs, retain both action files and compare the totals in each scores.json. The expected whole-pair totals are 0 and 40. Wrong finishes are 0 and 443. Original Glimmer timed out on all 1,432 installations.

For independent training, stay at the entry root in the same image. No selected adapter is needed. To verify the input without training, use `python -m competition.glimmer_repair.claims.act.forecast.scale.run prepare /tmp/repair-input-check plan 503` and compare its fit.json with the [recorded input digest](results/plan1-503/fit.json). The wrapper generates the dataset from tracked practice inputs, so no Hub dataset download is required. Use a different, absent output directory for the actual fit. The first command creates 4,212 rows and trains one epoch with seed 503. The second evaluates the new weights. Keep the new scores and digest separate even if the totals match. Report both whole pairs and wrong finishes. The optional prefix monitor in the [recipe notes](README.md) deliberately stops early and exits nonzero on drift.

```sh
m=competition.glimmer_repair.claims.act.forecast
d=competition/glimmer_repair/claims/act/forecast/scale
export PYTHONPATH="$PWD" PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
python -m "$m.scale.run" fit /tmp/repair-fit plan 503
bash "$d/compare.sh" /tmp/refit-eval /tmp/repair-fit/plan-503
```

The unmodified upstream tree lacks the competition evaluator. For an upstream comparison start at the entry root, supply an existing clean upstream checkout as UPSTREAM and use the same mounted adapter. Keep output paths new for every repetition.

```sh
set -eu
test "$(git -C "$UPSTREAM" rev-parse HEAD)" = db5cca3f2f529557a50dc9c76d116469dfbbdb32
tools=$(mktemp -d)
git archive HEAD competition/glimmer_repair | tar -x -C "$tools"
export GLIMMER_REPAIR_ROOT="$tools" PYTHONPATH="$tools" PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
cd "$UPSTREAM"
bash "$tools/competition/glimmer_repair/claims/act/forecast/scale/compare.sh" /tmp/upstream-eval /tmp/selected
```

Run any upstream fit from that same directory with those exports so the upstream trainer and templates are used. Training preparation, launch configuration and saved CPU replay passed there. Full upstream GPU execution remains unverified.

For an offline audit from the entry checkout, use the commands below. These read saved actions and require no adapter or network. The full replay includes the exploratory controls. The offline audit checks all manifest points against archived study summaries, selected brief figures and the credit arithmetic. It needs the full entry checkout including the earlier studies. It does not contact billing services or repeat historical model inference.

```sh
python -m competition.glimmer_repair.claims.act.forecast.replay_studies --all
python -m competition.glimmer_repair.claims.act.forecast.private_audit
```

## Regenerate the reviewer system

The manifest comparison scores one writer. To evaluate the released system, generate guided original predictions and evaluate all three saved writers. Load the root for 503 and reviewers/plan1-547 and reviewers/plan1-593 for the other two. The following commands instead measure an independent retraining experiment, which can produce different results. Each writer takes the other two as voters. Use the same pinned image and base revision. The commands below assume a fresh scratch directory on the GPU host. The three original Modal fits, three held-out writer evaluations and guided original rollout together posted $20.65419937 in the job ledger. Actual rerun costs can vary. To reuse a completed independent fit, supply its matching weights for that seed and skip that fit command. Never overwrite archived evidence.

```bash
set -eu
export PYTHONPATH="$PWD" PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
m=competition.glimmer_repair.claims.act.forecast.scale
out=$(mktemp -d)
mkdir "$out/base"
python -m "$m.prompted" "$out/guided" final
gzip -c "$out/guided/actions.jsonl" > "$out/base/guidedfinal.jsonl.gz"
for seed in 503 547 593; do
  python -m "$m.run" fit "$out/fit-$seed" plan "$seed"
  python -m "$m.run" evaluate "$out/plan1-$seed" final --weights "$out/fit-$seed/plan-$seed"
  gzip -c "$out/plan1-$seed/actions.jsonl" > "$out/plan1-$seed/final.jsonl.gz"
done
python -m "$m.coverage" --traces "$out" > "$out/coverage.json"
echo "$out"
```

Compare `groups.all` and each seed with [saved counts](results/coverage.json). The unprefixed verified, wrong and withheld_or_timeout fields give candidate 1. The retry and both fields give its controls. The extended fields include the later timeout experiment. The scorer replays feedback, rejects incomplete traces and does not require new scores to match the archive. The CPU path was checked with the four archived traces in a separate directory. New three-seed GPU generation remains unverified. Public release of a single adapter alone cannot regenerate this table.

## Incomplete fresh evaluation

The separate 380-second Modal job expired during the selected writer rollout. All 561 saved actions reproduced their feedback. Only 54 of 128 episodes finished. No full fresh writer score or end-to-end retry score is reported. The complete first-turn diagnostic reused 32 requests across four installations and a scripted controller. It cannot substitute for that missing result.

For a new attempt return to the entry root, reset PYTHONPATH to that root, pre-cache the model, mount prediction adapters 503, 547 and 593 in their plan-SEED directories under /tmp/weights, allow a longer timeout and use a fresh directory. The generator checks the three recorded digests. It scores only a complete rollout.

```sh
python -m competition.glimmer_repair.claims.act.forecast.scale.fresh --generate /tmp/weights --out /tmp/new-fresh
```

## Rebuild the local release folders

The entry contains the synthetic inputs, scripted teacher, pinned configuration, evaluator and saved actions. Training regenerates its inputs locally and needs the pinned base weights and Halo image. It never reads the selected adapter. The example paths in selected.yaml are generated by the fit wrapper. Historical worker paths in archived logs are provenance only.

The exact selected weights cannot be reconstructed from logs. The following optional command takes that separately stored file, verifies it against the archived digest and creates a new local directory. It makes no uploads. A different refit digest must stay separate.

```sh
python -m competition.glimmer_repair.claims.act.forecast.scale.package /tmp/hub-draft /tmp/selected/adapter_model.safetensors
```

The three folders correspond to the [selected writer](https://huggingface.co/morganlinton/muse-glimmer-30b-code-repair), [training set](https://huggingface.co/datasets/morganlinton/glimmer-code-repair-training) and [evaluation set](https://huggingface.co/datasets/morganlinton/glimmer-code-repair-evaluation). Each contains a card and the Apache 2.0 text from the [pinned base license](https://huggingface.co/meta-models/Muse-Glimmer-30B/blob/1297fd7dfeac4598948a5d15886968435c81c2b7/LICENSE). The evaluation card maps dev.json to validation and final.json to test. Training uses only plan/vanilla.jsonl. See the manifest for the exact revisions.

### Check the local package snapshot

From the checkout root, after the build above, compare the 13 files with the recorded SHA-256 digests. On macOS substitute `shasum -a 256 -c` for `sha256sum -c`.

```sh
checks="$PWD/competition/glimmer_repair/claims/act/forecast/scale/HUB_SHA256SUMS"
(cd /tmp/hub-draft && sha256sum -c "$checks")
git status --short
```

These digests cover the local packaging command. The full public release also includes reviewer weights and supplemental evaluation files. The adapter file is a separate input. CPU replay uses archived predictions, including the extra voters whose weights are outside this package. Rebuilding the folders cannot verify a new training run.
