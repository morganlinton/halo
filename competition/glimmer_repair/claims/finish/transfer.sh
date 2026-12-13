#!/usr/bin/env bash
set -euo pipefail
out=$1
p=competition/glimmer_repair
python -m competition.glimmer_repair.claims.finish.repair "$out"
git archive HEAD "$p/muse/predict.py" "$p/effort/audit/prompt_check/channel/predict.py" jinja-templates/muse-glimmer > "$out/source.tar"
COPYFILE_DISABLE=1 tar -rf "$out/source.tar" -C "$out" scope.jsonl git.jsonl repair.jsonl
gzip "$out/source.tar"
