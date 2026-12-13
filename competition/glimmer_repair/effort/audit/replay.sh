#!/usr/bin/env bash
# Run from a clean checkout. The output directory must be new.
set -euo pipefail
out=$1
mkdir "$out"
m=competition.glimmer_repair.effort
d=competition/glimmer_repair/effort
python -m "$m.evidence" "$d/held_out" > "$out/consistency.json"
diff "$d/held_out/consistency.json" "$out/consistency.json"
d=$d/audit/results
python -m "$m.audit.report" "$d" > "$out/report.json"
diff "$d/report.json" "$out/report.json"
python -m "$m.audit.decision" "$out/dashboard.html" --extra "$d" > "$out/decisions.json"
diff "$d/decisions.json" "$out/decisions.json"
python -m "$m.audit.stress" --extra "$d" > "$out/stress.json"
sqlite=$(python -c 'import sqlite3; print(sqlite3.sqlite_version)')
stress="$d/stress.json"
if test "$sqlite" = 3.45.1; then
    stress="$d/stress-sqlite-3.45.1.json"
fi
echo "Checking SQLite $sqlite against $stress"
diff "$stress" "$out/stress.json"
python -m "$m.audit.distinctions" "$d" > "$out/distinctions.json"
diff "$d/distinctions.json" "$out/distinctions.json"
for name in control replicate; do
    folder=control
    if test "$name" = replicate; then folder=repeat; fi
    python -m "$m.audit.$name" "$d/../$folder" > "$out/$folder.json"
    diff "$d/../$folder/report.json" "$out/$folder.json"
done
python -m "$m.audit.explore" "$d" "$out/routing.html"
python -m "$m.audit.consistency" > "$out/seed-intersections.json"
diff "$d/../consistency.json" "$out/seed-intersections.json"
echo 'All eight reports match the archives.'
