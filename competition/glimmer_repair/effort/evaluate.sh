#!/usr/bin/env bash
# Use a fresh output path. With no adapter, evaluate original Glimmer.
set -euo pipefail
root=$1
shift
m=competition.glimmer_repair
python -m "$m.effort.workflows" "$root" dev
python -m "$m.muse.predict" "$root/prompts.jsonl" "$root/answers.jsonl" "$@"
python -m "$m.effort.grade" "$root" "$root/answers.jsonl"
