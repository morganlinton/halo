# Run from the checkout root inside the Halo Hopper image on one H200.
set -eu -o pipefail
if [ "$#" -eq 0 ]; then
    out=$(mktemp -d "${TMPDIR:-/tmp}/glimmer-repair-release.XXXXXXXX")
else
    out=$1
    mkdir -- "$out"
fi
echo "When should a coding agent say “done”? outputs: $out"
python3 -m competition.glimmer_repair.spending_v2.data "$out/practice"
python3 -m competition.glimmer_repair.wording_pilot.quiz "$out/practice" "$out/frozen"
python3 -m competition.glimmer_repair.muse.train paired 41 "$out/frozen/inputs/balanced_new" "$out/trained"
python3 -m competition.glimmer_repair.release.evaluate "$out/scores" --adapter "$out/trained/checkpoint-8"
