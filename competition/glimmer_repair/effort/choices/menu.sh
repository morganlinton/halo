#!/usr/bin/env bash
set -euo pipefail
inputs=$(realpath "$1")
saved=$(realpath "$2")
out=$(realpath "$3")
test -f scripts/training/sft.py
mkdir "$out"
export PYTHONPATH="$PWD" WANDB_DISABLED=true TOKENIZERS_PARALLELISM=false
m=competition.glimmer_repair.muse
predict() {
 local name=$1 prompts=$2
 shift 2
 python -m "$m.predict" "$inputs/$prompts.jsonl" "/tmp/$name.jsonl" "$@"
 cp "/tmp/$name.jsonl" "$out/"
}
predict strong-swap swap
for arm in ordinary contrast; do
 expected=$(cut -d' ' -f1 "$saved/$arm/adapter.sha256")
 echo "$expected  $saved/$arm/adapter_model.safetensors" | sha256sum -c
 predict "$arm-swap" swap --adapter "$saved/$arm"
done
predict base-tools menu
for arm in ordinary contrast; do
 mkdir "/tmp/$arm"
 cp "$inputs/$arm.jsonl" "/tmp/$arm/vanilla.jsonl"
 python -m "$m.train" vanilla 41 "/tmp/$arm" "/tmp/$arm/model" >"/tmp/$arm.log" 2>&1 || { tail -30 "/tmp/$arm.log"; exit 1; }
 ckpt="/tmp/$arm/model/checkpoint-10"
 mkdir "$out/$arm"
 cp "/tmp/$arm/model.yaml" "$ckpt"/{trainer_state.json,adapter_config.json,adapter_model.safetensors} "$out/$arm/"
 sha256sum "$ckpt/adapter_model.safetensors" >"$out/$arm/adapter.sha256"
 predict "$arm-tools" menu --adapter "$ckpt"
done
