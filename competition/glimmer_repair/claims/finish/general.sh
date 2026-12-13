#!/usr/bin/env bash
set -euo pipefail
out=$1
shift
python -m competition.glimmer_repair.claims.finish.regression prepare "$out" "$@"
p=competition/glimmer_repair
git archive HEAD "$p/muse/predict.py" "$p/effort/audit/prompt_check/channel/predict.py" jinja-templates/muse-glimmer > "$out/source.tar"
COPYFILE_DISABLE=1 tar -rf "$out/source.tar" -C "$out" questions.jsonl
gzip "$out/source.tar"
