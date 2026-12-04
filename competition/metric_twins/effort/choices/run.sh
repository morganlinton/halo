#!/usr/bin/env bash
set -euo pipefail
inputs=$(realpath "$1")
out=$(realpath "$2")
mkdir "$out"
export PYTHONPATH="$PWD" WANDB_DISABLED=true TOKENIZERS_PARALLELISM=false
m=competition.metric_twins.muse
predict() {
 local label=$1 prompts=$2
 shift 2
 python -m "$m.predict" "$inputs/$prompts.jsonl" "/tmp/$label.jsonl" "$@"
 cp "/tmp/$label.jsonl" "$out/"
}
predict plain plain
predict strong strong
for arm in ordinary contrast; do
 mkdir "/tmp/$arm"
 cp "$inputs/$arm.jsonl" "/tmp/$arm/vanilla.jsonl"
 python -m "$m.train" vanilla 41 "/tmp/$arm" "/tmp/$arm/model" >"/tmp/$arm.log" 2>&1 || { tail -30 "/tmp/$arm.log"; exit 1; }
 ckpt="/tmp/$arm/model/checkpoint-10"
 mkdir "$out/$arm"
 cp "/tmp/$arm/model.yaml" "$ckpt"/{trainer_state.json,adapter_config.json,adapter_model.safetensors} "$out/$arm/"
 sha256sum "$ckpt/adapter_model.safetensors" >"$out/$arm/adapter.sha256"
 predict "$arm" strong --adapter "$ckpt"
done
