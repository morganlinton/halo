#!/usr/bin/env bash
# Build a minimal source archive. The answer key stays on the host.
set -euo pipefail
out=$1
mkdir "$out"
p=competition/metric_twins
src="$out/source.tar"
git archive HEAD "$p/muse/predict.py" "$p/effort/audit/prompt_check/channel/predict.py" jinja-templates/muse-glimmer > "$src"
if [[ ${2:-} == train ]]; then
    git archive HEAD "$p/muse/predict.py" "$p/muse/train.py" "$p/claims/validate.py" "$p/effort/audit/prompt_check/channel/predict.py" jinja-templates/muse-glimmer examples/sft/muse_glimmer halo scripts pyproject.toml > "$src"
    python -m competition.metric_twins.claims.lessons "$out/lessons"
    COPYFILE_DISABLE=1 tar -rf "$src" -C "$out" lessons/vanilla.jsonl
fi
gzip "$src"
