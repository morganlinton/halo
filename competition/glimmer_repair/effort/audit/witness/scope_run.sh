#!/usr/bin/env bash
set -euo pipefail
out=$(realpath "$1")
old=$(realpath "$2")
mkdir "$out"
export PYTHONPATH="$PWD" WANDB_DISABLED=true TOKENIZERS_PARALLELISM=false
m=competition.glimmer_repair
python -c 'import sys,pathlib; from competition.glimmer_repair.effort.reserved import verify; verify(pathlib.Path(sys.argv[1]))' "$old"
python -m "$m.effort.audit.witness.scope_run" "$out/build" > "$out/training.json"
cp "$out/build/prompts.jsonl" "$out/"
predict() {
    local name=$1
    shift
    echo "Predicting $name"
    python -m "$m.muse.predict" "$out/prompts.jsonl" "$out/$name.jsonl" --seed 41 "$@"
}
predict base
for seed in 41 42; do
    for arm in vanilla paired; do
        label=$arm-$seed
        predict "old-$label" --adapter "$old/$label"
        python -m "$m.muse.train" "$arm" "$seed" "$out/build/inputs" "$out/$label"
        predict "new-$label" --adapter "$out/$label"/checkpoint-*
    done
done
