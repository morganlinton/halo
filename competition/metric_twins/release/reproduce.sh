# Run from the checkout root inside the Halo Hopper image on one H200.
set -eu -o pipefail
out=${1:?Supply a new output directory outside the checkout}
mkdir -- "$out"
python3 -m competition.metric_twins.spending_v2.data "$out/practice"
python3 -m competition.metric_twins.wording_pilot.quiz "$out/practice" "$out/frozen"
python3 -m competition.metric_twins.muse.train paired 41 "$out/frozen/inputs/balanced_new" "$out/trained"
python3 -m competition.metric_twins.release.evaluate "$out/scores" --adapter "$out/trained/checkpoint-8"
