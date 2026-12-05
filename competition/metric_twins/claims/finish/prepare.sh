#!/usr/bin/env bash
set -euo pipefail
out=$1
mkdir "$out"
p=competition/metric_twins
python -m competition.metric_twins.claims.finish.data "$out/input"
git archive HEAD halo scripts/training examples/sft/muse_glimmer jinja-templates/muse-glimmer pyproject.toml \
 "$p/muse/train.py" "$p/muse/predict.py" "$p/claims/validate.py" "$p/effort/audit/prompt_check/channel/predict.py" > "$out/source.tar"
COPYFILE_DISABLE=1 tar -rf "$out/source.tar" -C "$out" input
gzip "$out/source.tar"
