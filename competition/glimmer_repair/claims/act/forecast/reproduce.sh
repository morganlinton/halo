#!/usr/bin/env bash
set -euo pipefail
out=${1:?Supply an unused output directory outside the checkout}
mkdir "$out"
out=$(cd "$out" && pwd)
m=competition.glimmer_repair.claims.act.forecast
python -m "$m.run" "$out/results"
python -m "$m.follow" "$out/results/follow" "$out/results" --fresh
python -m "$m.verify" --root "$out/results" --record
python -m "$m.executable" run "$out/pilot"
python -m "$m.executable" score "$out/pilot" --record
python -m "$m.repeat" run "$out/repeat" --pilot "$out/pilot"
python -m "$m.repeat" score "$out/repeat" --record
python -m "$m.certify" --root "$out/results" --record
python -m "$m.disagreement" --root "$out/results" --record
python -m "$m.offset_run" "$out/offset_results" "$out" --fresh --rehearse
python -m "$m.offset_score" --root "$out/offset_results" --record
python -m "$m.copy_control" --root "$out" --record
python -m "$m.rehearsal" --root "$out/offset_results/rehearsal" --record
python -m "$m.summary" --root "$out/results" > "$out/results/summary.json"
python -m "$m.format_audit" --root "$out" > "$out/results/format-audit.json"
python -m "$m.challenge" --root "$out" > "$out/results/challenge.json"
python -m "$m.review" --root "$out" > "$out/results/review.json"
for control in base trained; do
  python -m "$m.review" --root "$out" --control "$control" > "$out/results/review-$control.json"
done
