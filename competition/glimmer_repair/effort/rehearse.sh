#!/usr/bin/env bash
# From the checkout root in the pinned Hopper image. The output path must be fresh.
set -euo pipefail
out=$(realpath "$1")
selected=$(realpath "$2")
mkdir "$out"
export PYTHONPATH="$PWD" WANDB_DISABLED=true TOKENIZERS_PARALLELISM=false
m=competition.glimmer_repair
python -m "$m.effort.rehearse" verify "$selected" > "$out/selected-hashes.json"
python -m "$m.effort.rehearse" prepare "$out"
python -m "$m.effort.prepare" "$out/build" > "$out/training.json"
python -m "$m.muse.train" vanilla 41 "$out/build/inputs" "$out/trained"
fresh="$out/trained/checkpoint-11"
sha256sum "$fresh/adapter_model.safetensors" > "$out/retrained.sha256"
python -m "$m.muse.predict" "$out/prompts.jsonl" "$out/base.jsonl"
python -m "$m.muse.predict" "$out/prompts.jsonl" "$out/selected.jsonl" --adapter "$selected"
python -m "$m.muse.predict" "$out/prompts.jsonl" "$out/retrained.jsonl" --adapter "$fresh"
python -m "$m.effort.rehearse" score "$out" > "$out/report.json"
