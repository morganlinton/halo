#!/usr/bin/env bash
# Run in the pinned Halo image from the entry checkout with a fresh output directory.
set -euo pipefail
out=${1:?output directory}
weights=${2:?adapter directory}
export PYTHONPATH="${METRIC_TWINS_ROOT:-$PWD}${PYTHONPATH:+:$PYTHONPATH}"
module=competition.metric_twins.claims.act.forecast.scale
mkdir "$out"
python3 -m "$module.run" evaluate "$out/base" final
python3 -m "$module.run" evaluate "$out/trained" final --weights "$weights"
python3 -m "$module.run" verify "$out/base" final
python3 -m "$module.run" verify "$out/trained" final
