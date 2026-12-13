#!/usr/bin/env bash
# Reproduce the saved candidate comparison in the pinned Halo image.
set -euo pipefail
out=$(realpath "$1")
adapter=$(realpath "$2")
mkdir "$out"
export PYTHONPATH="$PWD" WANDB_DISABLED=true TOKENIZERS_PARALLELISM=false
m=competition.glimmer_repair.effort
python -m "$m.rehearse" verify "$adapter" > "$out/weights.json"
for seed in 41 42 43; do
    python -m "$m.reserved" "$out/base-$seed" --base --seed "$seed"
    python -m "$m.reserved" "$out/selected-$seed" --adapter "$adapter" --seed "$seed"
done
