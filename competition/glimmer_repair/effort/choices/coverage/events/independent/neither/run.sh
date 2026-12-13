#!/usr/bin/env bash
set -euo pipefail
inputs=$(realpath "$1")
out=$(realpath "$2")
test -f scripts/training/sft.py
saved=$(realpath "$3")
mkdir "$out"
export PYTHONPATH="$PWD" WANDB_DISABLED=true TOKENIZERS_PARALLELISM=false
m=competition.glimmer_repair.muse
predict() {
 local name=$1
 shift
 python -m competition.glimmer_repair.effort.choices.coverage.events.predict "$inputs/probe.jsonl" "/tmp/$name.jsonl" "$@"
 cp "/tmp/$name.jsonl" "$out/"
}
predict base
for seed in 41 42 43; do
 old=reversed-$seed
 tmp=$(mktemp -d)
 cp "$saved/$old"/{adapter.sha256,adapter_model.safetensors,adapter_config.json} "$tmp/"
 echo "$(cut -d' ' -f1 "$tmp/adapter.sha256")  $tmp/adapter_model.safetensors" | sha256sum -c
 predict "previous-$seed" --adapter "$tmp"
 for arm in balanced neither; do
  name=$arm-$seed
  mode=vanilla
  mkdir "/tmp/$name"
  cp "$inputs/$arm.jsonl" "/tmp/$name/$mode.jsonl"
  python -m "$m.train" "$mode" "$seed" "/tmp/$name" "/tmp/$name/model" >"/tmp/$name.log" 2>&1 || { tail -30 "/tmp/$name.log"; exit 1; }
  ckpt="/tmp/$name/model/checkpoint-16"
  mkdir "$out/$name"
  cp "/tmp/$name/model.yaml" "$ckpt"/{trainer_state.json,adapter_config.json,adapter_model.safetensors} "$out/$name/"
  sha256sum "$ckpt/adapter_model.safetensors" >"$out/$name/adapter.sha256"
  predict "$name" --adapter "$ckpt"
 done
done
