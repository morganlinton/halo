#!/usr/bin/env bash
# Run from the checkout root inside the pinned Halo image on one H200.
set -euo pipefail
root=$(realpath "$1")
export PYTHONPATH="$PWD"
export WANDB_DISABLED=true TOKENIZERS_PARALLELISM=false
m=competition.glimmer_repair
python -m "$m.effort.prepare" "$root"
predict() {
    local label=$1
    shift
    python -m "$m.muse.predict" "$root/dev/prompts.jsonl" "$root/$label.jsonl" "$@"
    python -m "$m.effort.grade" "$root/dev" "$root/$label.jsonl" > "$root/$label-score.json"
}
predict base
for seed in 41 42 43; do
    for arm in vanilla paired; do
        label=$arm-$seed
        python -m "$m.muse.train" "$arm" "$seed" "$root/inputs" "$root/$label"
        predict "$label" --adapter "$root/$label"/checkpoint-*
    done
done
