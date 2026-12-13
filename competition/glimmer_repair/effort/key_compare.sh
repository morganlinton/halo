#!/usr/bin/env bash
# Run in the pinned Halo image on one H200. Historical predictions stay fixed.
set -euo pipefail
root=$(realpath "$1")
m=competition.glimmer_repair
export PYTHONPATH="$PWD" WANDB_DISABLED=true TOKENIZERS_PARALLELISM=false
python -m "$m.effort.key_mix" "$root"
mkdir "$root/predictions"
python -m "$m.muse.predict" "$root/prompts.jsonl" "$root/predictions/base.jsonl"
for seed in 41 42 43; do
    for arm in vanilla paired; do
        label=$arm-$seed
        python -m "$m.muse.train" "$arm" "$seed" "$root/inputs" "$root/$label"
        python -m "$m.muse.predict" "$root/prompts.jsonl" "$root/predictions/$label.jsonl" --adapter "$root/$label"/checkpoint-*
        if [[ $# -gt 1 ]]; then
            adapter="$2/$label"
            expected=$(cut -d' ' -f1 "competition/glimmer_repair/effort/results/training/$label/adapter.sha256")
            echo "$expected  $adapter/adapter_model.safetensors" | sha256sum -c
            python -m "$m.muse.predict" "$root/glossary.jsonl" "$root/predictions/old-$label.jsonl" --adapter "$adapter"
        else
            cp "competition/glimmer_repair/effort/key_results/predictions/old-$label.jsonl" "$root/predictions/"
        fi
    done
done
python -m "$m.effort.key_report" "$root/dev" "$root/predictions" > "$root/report.json"
