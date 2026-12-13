#!/usr/bin/env bash
set -euo pipefail
inputs=$(realpath "$1")
out=$(realpath "$2")
test -f scripts/training/sft.py
mkdir "$out"
export PYTHONPATH="$PWD" WANDB_DISABLED=true TOKENIZERS_PARALLELISM=false
m=competition.glimmer_repair.muse
predict() {
 local name=$1 task=$2
 shift 2
 python -m "$m.predict" "$inputs/$task-probe.jsonl" "/tmp/$name.jsonl" "$@"
 cp "/tmp/$name.jsonl" "$out/"
}
for arm in direct witness sources; do predict "base-$arm" "$arm"; done
for seed in 41 42 43; do
 for arm in direct witness sources shuffled paired; do
  name=$arm-$seed
  mode=vanilla
  task=$arm
  if [[ $arm == paired || $arm == shuffled ]]; then mode=paired; task=sources; fi
  mkdir "/tmp/$name"
  cp "$inputs/$arm.jsonl" "/tmp/$name/$mode.jsonl"
  python -m "$m.train" "$mode" "$seed" "/tmp/$name" "/tmp/$name/model" >"/tmp/$name.log" 2>&1 || { tail -30 "/tmp/$name.log"; exit 1; }
  ckpt="/tmp/$name/model/checkpoint-8"
  mkdir "$out/$name"
  cp "/tmp/$name/model.yaml" "$ckpt"/{trainer_state.json,adapter_config.json,adapter_model.safetensors} "$out/$name/"
  sha256sum "$ckpt/adapter_model.safetensors" >"$out/$name/adapter.sha256"
  predict "$name" "$task" --adapter "$ckpt"
 done
done
