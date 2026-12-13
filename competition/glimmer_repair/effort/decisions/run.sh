#!/usr/bin/env bash
# Run from checkout root inside the pinned Halo image. Inputs contain only training rows and probe prompts.
set -euo pipefail
inputs=$(realpath "$1")
saved=$(realpath "$2")
out=$(realpath "$3")
mkdir "$out"
export PYTHONPATH="$PWD" TOKENIZERS_PARALLELISM=false WANDB_DISABLED=true
d=competition/glimmer_repair/effort
m=competition.glimmer_repair.muse
for file in control/paired.jsonl probe/prompts.jsonl; do
    expected=$(awk -v f="$file" '$2==f {print $1}' "$d/decisions/frozen.sha256")
    echo "$expected  $inputs/$file" | sha256sum -c
done
predict() {
    local label=$1
    shift
    python -m "$m.predict" "$inputs/probe/prompts.jsonl" "/tmp/$label.jsonl" "$@"
    cp "/tmp/$label.jsonl" "$out/"
}
predict base
for seed in 41 42 43; do
    for arm in vanilla paired; do
        name=$arm-$seed
        expected=$(cut -d' ' -f1 "$d/results/training/$name/adapter.sha256")
        echo "$expected  $saved/$name/adapter_model.safetensors" | sha256sum -c
        echo "79cfeefbe165ca7da46f727ead60487d99b756ee9048638567258d87771f2683  $saved/$name/adapter_config.json" | sha256sum -c
        predict "$name" --adapter "$saved/$name"
    done
    name=shuffled-$seed
    python -m "$m.train" paired "$seed" "$inputs/control" "/tmp/$name" >"/tmp/$name.log" 2>&1 || {
        tail -30 "/tmp/$name.log"
        exit 1
    }
    ckpt=/tmp/$name/checkpoint-11
    mkdir "$out/$name"
    cp "/tmp/$name.yaml" "$ckpt/"{trainer_state.json,adapter_config.json,adapter_model.safetensors} "$out/$name/"
    sha256sum "$ckpt/adapter_model.safetensors" >"$out/$name/adapter.sha256"
    predict "$name" --adapter "$ckpt"
done
