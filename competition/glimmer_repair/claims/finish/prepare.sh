#!/usr/bin/env bash
set -euo pipefail
out=$1
mkdir "$out"
p=competition/glimmer_repair
case ${2:-train} in
  train) python -m competition.glimmer_repair.claims.finish.data "$out/input" ;;
  varied) python -m competition.glimmer_repair.claims.finish.varied "$out/input/evidence" ;;
  delivery)
    python -m competition.glimmer_repair.claims.finish.data "$out/scope"
    python -m competition.glimmer_repair.claims.finish.delivery "$out/local"
    for order in decision evidence; do
      mkdir -p "$out/input/$order"
      cp "$out/scope/$order/questions.jsonl" "$out/input/$order/cross.jsonl"
      cp "$out/local/$order.jsonl" "$out/input/$order/questions.jsonl"
    done ;;
  *) exit 2 ;;
esac
git archive HEAD halo scripts/training examples/sft/muse_glimmer jinja-templates/muse-glimmer pyproject.toml \
 "$p/muse/train.py" "$p/muse/predict.py" "$p/claims/validate.py" "$p/effort/audit/prompt_check/channel/predict.py" > "$out/source.tar"
COPYFILE_DISABLE=1 tar -rf "$out/source.tar" -C "$out" input
gzip "$out/source.tar"
