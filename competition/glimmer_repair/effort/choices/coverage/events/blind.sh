#!/usr/bin/env bash
set -euo pipefail
probe=$(realpath "$1")
saved=$(realpath "$2")
out=$(realpath "$3")
mkdir "$out"
export PYTHONPATH="$PWD" WANDB_DISABLED=true TOKENIZERS_PARALLELISM=false
m=competition.glimmer_repair.effort.choices.coverage.events.predict
python -m "$m" "$probe" "$out/base.jsonl"
for seed in 41 42 43; do
 name=event-$seed
 tmp=$(mktemp -d)
 cp "$saved/$name"/{adapter.sha256,adapter_model.safetensors,adapter_config.json} "$tmp/"
 echo "$(cut -d' ' -f1 "$tmp/adapter.sha256")  $tmp/adapter_model.safetensors" | sha256sum -c
 python -m "$m" "$probe" "$tmp/output.jsonl" --adapter "$tmp"
 cp "$tmp/output.jsonl" "$out/$name.jsonl"
done
