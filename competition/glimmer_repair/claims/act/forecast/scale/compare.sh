#!/usr/bin/env bash
# Run in the pinned Halo image from the entry checkout with a fresh output directory.
set -euo pipefail
out=${1:?output directory}
weights=${2:?adapter directory}
export PYTHONPATH="${GLIMMER_REPAIR_ROOT:-$PWD}${PYTHONPATH:+:$PYTHONPATH}"
module=competition.glimmer_repair.claims.act.forecast.scale
for name in adapter_config.json adapter_model.safetensors weights.sha256; do
    if [[ ! -s "$weights/$name" ]]; then
        echo "Missing or empty $weights/$name. See scale/RERUN.md for adapter prerequisites." >&2
        exit 1
    fi
done
python3 - "$weights" <<'CHECK'
import hashlib
import sys
from pathlib import Path

folder = Path(sys.argv[1])
with (folder / "adapter_model.safetensors").open("rb") as stream:
    actual = hashlib.file_digest(stream, "sha256").hexdigest()
if actual != (folder / "weights.sha256").read_text().strip():
    sys.exit("Adapter digest mismatch before inference")
CHECK
mkdir "$out"
python3 -m "$module.run" evaluate "$out/base" final
python3 -m "$module.run" evaluate "$out/trained" final --weights "$weights"
python3 -m "$module.run" verify "$out/base" final
python3 -m "$module.run" verify "$out/trained" final
