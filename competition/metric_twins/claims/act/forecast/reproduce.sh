#!/usr/bin/env bash
set -euo pipefail
out=${1:?Supply an unused output directory outside the checkout}
m=competition.metric_twins.claims.act.forecast
python -m "$m.run" "$out"
python -m "$m.follow" "$out/follow" "$out" --fresh
python -m "$m.verify" --root "$out" --record
