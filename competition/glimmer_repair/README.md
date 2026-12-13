# When should a coding agent say “done”?

[Predict before probing](claims/act/forecast/FINDINGS.md) tests whether Glimmer can derive the expected behavior, use tool output and finish the repair.

[When does Glimmer act on a failed example?](claims/act/evidence/FINDINGS.md) compares six Halo runs and tests what happens when the request reverses.

[After the tests pass](claims/act/recover/FINDINGS.md) compares Glimmer repairs across three training seeds and traces what happens when the agent sees a wrong result.

The newest experiment asks [whether Glimmer can finish the coding task itself](claims/act/FINDINGS.md). It uses a separate adapter.

The private contest candidate asks [whether a coding agent finished the requested work](claims/finish/README.md). Start with [the evidence and limitations](claims/finish/FINDINGS.md). The earlier SQL selection below records a previous stage of the project.

**Teaching AI to measure AI**

Can an AI analyst measure coding-agent workflows accurately? Start with the [latest consistency comparison](effort/key_results/README.md), [initial results](effort/results/README.md), [coding workflow experiment](effort/README.md) and [contest plan](CONTEST.md).

## Earlier experiments

Run the commands from the repository root. The fixture builder, grader and CPU tests use Python 3.12 and its standard library. The Linux grader also needs the system library `libseccomp.so.2`. macOS uses its system sandbox.

## Run the hoodie demo

```bash
D=$(mktemp -d)
uv run --no-project --python 3.12 -m competition.glimmer_repair.smoke "$D/demo"
uv run --no-project --python 3.12 -m unittest -v competition.glimmer_repair.test_glimmer_repair
```

`demo/questions.jsonl` contains the questions, metric definitions and gold SQL. The three SQLite files live in `demo/train/train-000/`. In the first fixture one January purchase comes back in January. On the boundary fixture a customer also returns a December purchase on January 1. Both queries give 1 on the first fixture. Counting by order date still gives 1 on the second, while counting by return date gives 2. The third fixture has no orders in the window.

## Run the baseline on your Mac

The following creates an isolated environment and downloads the public model at the pinned revision. Allow about 8 GB for weights. `mps` uses Apple silicon locally. Use a fresh output directory per run.

```bash
D=$(mktemp -d)
uv venv --python 3.12 "$D/venv"
uv pip install --python "$D/venv/bin/python" torch==2.10.0 transformers==5.24.1 peft==0.22.0 pyyaml
P="$D/venv/bin/python"
"$P" -m competition.glimmer_repair.generate "$D/retail" --seed 41
"$P" -m competition.glimmer_repair.infer "$D/retail" "$D/base.jsonl" --report "$D/base.json" --device mps --split probe
"$P" -m competition.glimmer_repair.prepare "$D/retail" "$D/recipes"
```

The inference command generates and scores one output per question. To rescore saved predictions on CPU, run:

```bash
"$P" -m competition.glimmer_repair.evaluate "$D/retail" "$D/base.jsonl" --split probe
```

The [recorded probe](results/base-probe.json) used Qwen revision `cdbee75f17c01a7cc42f958dc650907174af0554`, BF16, greedy decoding and 256 new tokens. It scored 2/3 pairs, 4/6 single questions and 0/2 clarifications. Both denominator queries referred to a refund column on the receipt table. On the ambiguous date question the model silently picked sale date. The [predictions](results/base-probe.jsonl) preserve the original responses. The [full development report](results/base-dev.json) includes the probe. Across its four stores the base scored 8/12 pairs and 0/8 clarifications. Of 32 SQL attempts, 12 failed to execute and four guessed a definition on an ambiguous prompt. Every executable answer to an answerable question passed. These results identify a clarification and schema-reading problem. A separate [harder practice quiz](results/harder-practice/README.md) records executable queries that returned the wrong amounts.

## Generate the training and evaluation data

Seed 41 generates 48 training scenarios, four development scenarios and eight reserved final scenarios. Each has three answerable pairs and two ambiguous prompts. The generator assigns a complete schema layout, wording family and purchase period to a partition before making questions. The two training layouts store the return date on the order. One stores dispatches separately. Development puts refunds in a separate table. The final layout stores purchases and returns as dated events. All rows are synthetic. Schema families and wording families change together, so this experiment measures their combined effect.

Each pair shares three fixtures. For every question the generator checks the SQL against counts calculated directly from the Python retail records. It rejects pairs that differ on the coincident fixture or agree on the boundary fixture. SQL scoring compares column count and rows across every fixture, including duplicates. It uses exact SQLite numeric values and compares sequence only for an ordered contract. The initial retail questions all ask for scalars.

The candidate SQL runs in its own Python process against in-memory copies. The worker restricts system calls on Linux or uses a macOS sandbox, checks that file and network access fail, and then executes one statement under a SQLite authorizer with query-only mode. It limits SQL length, functions, result rows and bytes, SQLite memory and VM instructions. The parent enforces a wall-clock timeout. Sandbox setup errors stop scoring. Docker Desktop running the x86 Halo image through Rosetta rejects the seccomp filter. Use the native macOS worker on Apple silicon or native Linux for scoring.

The grader accepts a single query or one clarification question. Clarifications use an English rule for date basis or denominator population. Inspect unmatched wording before interpreting that score. Valid SQL per attempt includes guesses on ambiguous prompts. False clarifications use all answerable prompts as their denominator. An executable wrong answer is a behavioral proxy for an unqualified guess. This version does not estimate model confidence.

For the spending-only comparison, use the [frozen dataset and training plan](spending_v1/README.md). It has its own development set and reserved quiz.

## First Hugging Face run

One H200 completed two training steps in 57 seconds of job runtime on December 2. The trainer reported 4.817 seconds in its training loop. The downloaded adapter matched the SHA-256 digest in the job log. On the same Mac and eight-question probe as the base model, it scored 2/3 pairs, 4/6 answerable questions and 0/2 clarifications, matching the base on each measure. The [run record](results/hf-smoke) includes the recipe, losses, predictions and scores. [Hugging Face job](https://huggingface.co/jobs/morganlinton/6b10694d219d723235d4a6e8)

## Use competition credits for a smoke run

If you choose Modal, use the competition claim instructions for your account and check its credit balance before launching. The optional Modal launcher uses one H100, two training steps, zero retries and a 900-second function timeout. It mounts the generator and recipe builder into the pinned Hopper image, which contains the same official base recipe as the checkout. It keeps the checkpoint on a private volume named `glimmer-repair-smoke`. A cold model download consumes some of the time allowance.

To repeat the smoke on Modal with an approved compute allowance, use the following commands from the checkout on your Mac. The CLI prints the adapter path on success. The Linux-host commands below are an alternative way to run the same smoke.

```bash
uv tool install --python 3.12 modal==1.7.0
modal setup
modal run competition/glimmer_repair/modal_smoke.py::train
```

## Run Halo on a Linux GPU host

Use a supported x86-64 Linux host with one H100, Docker and the NVIDIA driver. The checkout starts at Halo `e4048dd7cbbfbc71dacf58281fa0f9063675af9f`. The [starting recipe](../../examples/sft/qwen3/qwen3-4b-ultrachat-lora.yaml) supplies the LoRA targets, rank 64, alpha 128, cosine schedule, packing and learning rate. The generated configs use the pinned model, local JSONL, 1,024 tokens, batch one, one warm-up step and local logging. Training uses both assistant turns and evaluation always presents one fresh question. Training-time evaluation is disabled.

On the GPU host, choose a scratch volume with room for the model, token cache and adapters. The example creates one run directory on the current user's disk. Check free space and change the parent directory if a larger data volume is mounted elsewhere.

```bash
export HALO_SCRATCH=$(mktemp -d "$HOME/glimmer-repair.XXXXXX")
D="$HALO_SCRATCH"
df -h "$D"
uv tool install --python 3.12 whitehalo==1.3.0
whitehalo doctor --scratch "$D"
whitehalo setup --arch hopper
python3.12 -m competition.glimmer_repair.generate "$D/retail" --seed 41
whitehalo shell --scratch "$D" --env-file none -- python -m competition.glimmer_repair.prepare "$D/retail" "$D/recipes"
whitehalo launch sft "$D/recipes/smoke.yaml" -n 1 --gpus 0 --scratch "$D" --env-file none --dry-run
```

To repeat the two-step paired SFT run on a Linux GPU host, allow one H100 for 15 warm minutes (0.25 GPU-hours), plus cold image or model staging time if the provider bills for it. This is a planning estimate. Check the actual credit balance and provider rate before launch.

```bash
whitehalo launch sft "$D/recipes/smoke.yaml" -n 1 --gpus 0 --scratch "$D" --env-file none
whitehalo shell --scratch "$D" --env-file none -- python -m competition.glimmer_repair.infer "$D/retail" "$D/smoke.jsonl" --report "$D/smoke.json" --adapter "$D/recipes/smoke-checkpoints/checkpoint-2" --split probe
```

Check for finite loss, a loadable adapter and eight scored outputs before approving the full comparison. The smoke score measures the wiring. For the comparison, first rerun the base on the same GPU as both adapters. Run each arm once per training seed on the same training set. The commands below show seed 41. For repeated training, use a fresh recipes directory and set the same `--seed` and `--data_seed` after the launcher's `--` for both arms.

```bash
whitehalo shell --scratch "$D" --env-file none -- python -m competition.glimmer_repair.infer "$D/retail" "$D/base-dev.jsonl" --report "$D/base-dev.json" --split dev
for arm in vanilla paired; do
  whitehalo launch sft "$D/recipes/$arm.yaml" -n 1 --gpus 0 --scratch "$D" --env-file none || break
  adapter=$(find "$D/recipes/$arm-checkpoints" -name adapter_config.json -printf '%h\n' | sort -V | tail -1)
  whitehalo shell --scratch "$D" --env-file none -- python -m competition.glimmer_repair.infer "$D/retail" "$D/$arm-dev.jsonl" --report "$D/$arm-dev.json" --adapter "$adapter" --split dev || break
done
```

Vanilla SFT sees shuffled independent questions. Paired SFT sees randomized twin order inside a two-turn conversation, so the second answer can attend to the first. Ambiguous questions stay independent. Both arms use one epoch and the same prompt-answer multiset. With seed 41 each has 85,404 rendered tokens and 23,574 tokens of answer text before Halo packing. The longest paired row has 520 tokens. `prepare` verifies the answer exposure, token budgets and context limit. Halo 1.3.0's CPU packing check produced 90 vanilla rows and 89 paired rows, with exactly 25,110 supervised tokens per arm. Record actual steps, trained tokens, time and peak memory from the jobs.

Reserve `--split test` until the prompt, grader and adapter choices are frozen. Compare the base, vanilla and paired models using the same device, prompt, decoding, data and seed. Report all three seeds and per-slice failures, including valid SQL with the wrong result and false clarifications. The final comparative scores, GPU runtime and peak memory are pending.
