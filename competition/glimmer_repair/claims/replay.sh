#!/usr/bin/env bash
set -euo pipefail
out=$1
mkdir "$out"
m=competition.glimmer_repair.claims
p=competition/glimmer_repair/claims
python -m "$m.report" "$p/results" > "$out/report.json"
cmp "$out/report.json" "$p/results/report.json"
python -m "$m.controls_report" "$p/results" > "$out/controls.json"
cmp "$out/controls.json" "$p/results/controls.json"
python -m "$m.holdout" "$out/quiz"
python -m "$m.demo" "$out/quiz/key.jsonl" "$out/receipts.html" "$p/results/original.jsonl" "$p/results/trained.jsonl"
python -m "$m.green" "$out/green.html"
python -m "$m.witness.score" "$p/witness/results" > "$out/values.json"
cmp "$out/values.json" "$p/witness/results/report.json"
python -m "$m.witness.demo" "$out/values.html"
python -m "$m.witness.route" "$p/witness/results" > "$out/routes.json"
cmp "$out/routes.json" "$p/witness/results/routes.json"
python -m "$m.witness.route" "$p/witness/transfer_results" --transfer > "$out/transfer.json"
cmp "$out/transfer.json" "$p/witness/transfer_results/routes.json"
python -m "$m.witness.overview" "$out/comparison.html"
python -m "$m.witness.audit" > "$out/consistency.json"
cmp "$out/consistency.json" "$p/witness/results/consistency.json"
python -m "$m.witness.lesson" "$out/lesson.html"
echo 'All six reports matched. Open lesson.html for the training walkthrough.'
