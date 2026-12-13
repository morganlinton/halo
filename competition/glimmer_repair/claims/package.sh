#!/usr/bin/env bash
# Build a minimal source archive. The answer key stays on the host.
set -euo pipefail
out=$1
mkdir "$out"
p=competition/glimmer_repair
src="$out/source.tar"
git archive HEAD "$p/muse/predict.py" "$p/effort/audit/prompt_check/channel/predict.py" jinja-templates/muse-glimmer > "$src"
if [[ ${2:-} == train || ${2:-} == witness ]]; then
    git archive HEAD "$p/muse/predict.py" "$p/muse/train.py" "$p/claims/validate.py" "$p/effort/audit/prompt_check/channel/predict.py" jinja-templates/muse-glimmer examples/sft/muse_glimmer halo scripts pyproject.toml > "$src"
    if [[ $2 == witness ]]; then
        python -m competition.glimmer_repair.claims.witness.data "$out/lessons"
    else
        python -m competition.glimmer_repair.claims.lessons "$out/lessons"
    fi
    python - "$src" "$out" <<'PYTHON'
import sys, tarfile
from pathlib import Path

name = "lessons/vanilla.jsonl"
path = Path(sys.argv[2]) / name
with tarfile.open(sys.argv[1], "a") as archive:
    archive.add(path, arcname=name)
with tarfile.open(sys.argv[1]) as archive:
    if archive.extractfile(name).read() != path.read_bytes():
        raise ValueError("Missing or altered training data")
PYTHON
fi
gzip "$src"
