#!/usr/bin/env bash
# Run from a clean checkout. The output directory must be new.
set -euo pipefail
out=$1
mkdir "$out"
m=competition.metric_twins.effort
d=competition/metric_twins/effort
python -m "$m.evidence" "$d/held_out" > "$out/consistency.json"
diff "$d/held_out/consistency.json" "$out/consistency.json"
d=$d/audit/results
python -m "$m.audit.report" "$d" > "$out/report.json"
diff "$d/report.json" "$out/report.json"
python -m "$m.audit.decision" "$out/dashboard.html" --extra "$d" > "$out/decisions.json"
diff "$d/decisions.json" "$out/decisions.json"
python -m "$m.audit.stress" --extra "$d" > "$out/stress.json"
diff "$d/stress.json" "$out/stress.json"
python -m "$m.audit.distinctions" "$d" > "$out/distinctions.json"
diff "$d/distinctions.json" "$out/distinctions.json"
echo 'All five reports match the archives.'
