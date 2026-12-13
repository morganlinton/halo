#!/usr/bin/env bash
set -euo pipefail
prompts=$(realpath "$1")
saved=$(realpath "$2")
out=$(realpath "$3")
mkdir "$out"
export PYTHONPATH="$PWD" WANDB_DISABLED=true TOKENIZERS_PARALLELISM=false
predict() {
 local name=$1
 shift
 python -m competition.glimmer_repair.muse.predict "$prompts" "/tmp/$name.jsonl" "$@"
 cp "/tmp/$name.jsonl" "$out/"
}
predict base
for seed in 41 42 43; do
 for arm in ordinary shuffled paired; do
  name=$arm-$seed
  expected=$(cut -d' ' -f1 "$saved/$name/adapter.sha256")
  echo "$expected  $saved/$name/adapter_model.safetensors" | sha256sum -c
  predict "$name" --adapter "$saved/$name"
 done
done
