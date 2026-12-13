#!/usr/bin/env bash
# Run once in the pinned Halo Hopper image with a fresh absolute output directory.
set -euo pipefail
out=$(realpath "$1")
mkdir "$out"
export PYTHONPATH="$PWD" WANDB_DISABLED=true TOKENIZERS_PARALLELISM=false
m=competition.glimmer_repair
python -m "$m.effort.prepare" "$out/build" > "$out/training.json"
python -m "$m.muse.train" vanilla 41 "$out/build/inputs" "$out/trained"
python -m "$m.effort.reserved" "$out/base" --base --seed 41
python -m "$m.effort.reserved" "$out/fresh" --adapter "$out/trained/checkpoint-11" --seed 41
