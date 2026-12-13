#!/usr/bin/env bash
set -euo pipefail
out=$1
shift
python -m competition.metric_twins.claims.finish.regression prepare "$out" "$@"
p=competition/metric_twins
git archive HEAD "$p/muse/predict.py" "$p/effort/audit/prompt_check/channel/predict.py" jinja-templates/muse-glimmer > "$out/source.tar"
COPYFILE_DISABLE=1 tar -rf "$out/source.tar" -C "$out" questions.jsonl
gzip "$out/source.tar"
