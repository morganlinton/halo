# Run from the checkout root inside the Halo Hopper image on one H200.
set -eu -o pipefail
if [ "$#" -eq 0 ]; then
    out=$(mktemp -d "${TMPDIR:-/tmp}/metric-twins-release.XXXXXXXX")
else
    out=$1
    mkdir -- "$out"
fi
echo "Metric Twins outputs: $out"
python3 -m competition.metric_twins.spending_v2.data "$out/practice"
python3 -m competition.metric_twins.wording_pilot.quiz "$out/practice" "$out/frozen"
python3 -m competition.metric_twins.muse.train paired 41 "$out/frozen/inputs/balanced_new" "$out/trained"
python3 -m competition.metric_twins.release.evaluate "$out/scores" --adapter "$out/trained/checkpoint-8"
