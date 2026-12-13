#!/usr/bin/env bash
set -euo pipefail
out=$1
p=competition/glimmer_repair
python -m competition.glimmer_repair.claims.finish.confirm prepare "$out"
python -m competition.glimmer_repair.claims.finish.varied "$out/practice"
git archive HEAD halo scripts/training examples/sft/muse_glimmer jinja-templates/muse-glimmer pyproject.toml \
 "$p/claims/finish/"{compare.sh,confirm.py,data.py,delivery.py,stories.py,field.py,repair.py,score.py,diagnose.py,transfer_score.py} \
 "$p/claims/probe.py" "$p/claims/score.py" "$p/effort/choices/build.py" \
 "$p/muse/train.py" "$p/muse/predict.py" "$p/claims/validate.py" "$p/effort/audit/prompt_check/channel/predict.py" > "$out/source.tar"
COPYFILE_DISABLE=1 tar -rf "$out/source.tar" -C "$out" confirm.jsonl
COPYFILE_DISABLE=1 tar -rf "$out/source.tar" -C "$out/practice" vanilla.jsonl
gzip "$out/source.tar"
