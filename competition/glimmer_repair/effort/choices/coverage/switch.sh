#!/usr/bin/env bash
set -euo pipefail
inputs=$(realpath "$1")
saved=$(realpath "$2")
out=$(realpath "$3")
mkdir "$out"
export PYTHONPATH="$PWD" WANDB_DISABLED=true TOKENIZERS_PARALLELISM=false
predict() {
 local name=$1 task=$2
 shift 2
 python -m competition.glimmer_repair.muse.predict "$inputs/$task-probe.jsonl" "/tmp/$name.jsonl" "$@"
 cp "/tmp/$name.jsonl" "$out/"
}
for arm in direct witness sources; do predict "base-$arm" "$arm"; done
for seed in 41 42 43; do
 for arm in direct witness sources shuffled paired; do
  name=$arm-$seed
  task=$arm
  if [[ $arm == paired || $arm == shuffled ]]; then task=sources; fi
  local_copy=$(mktemp -d)
  cp "$saved/$name"/{adapter.sha256,adapter_model.safetensors,adapter_config.json} "$local_copy/"
  expected=$(cut -d' ' -f1 "$local_copy/adapter.sha256")
  echo "$expected  $local_copy/adapter_model.safetensors" | sha256sum -c
  predict "$name" "$task" --adapter "$local_copy"
  rm "$local_copy"/{adapter.sha256,adapter_model.safetensors,adapter_config.json}
  rmdir "$local_copy"
 done
done
