#!/usr/bin/env bash
# Run from the checkout root in the pinned Halo image. The output directory must be new.
set -euo pipefail
out=$1
adapter=$2
mkdir "$out"
m=competition.glimmer_repair.claims.finish.confirm
python3 -m "$m" evaluate "$out/base"
python3 -m "$m" evaluate "$out/selected" --adapter "$adapter"
cmp "$out/base/confirm.jsonl" "$out/selected/confirm.jsonl"
