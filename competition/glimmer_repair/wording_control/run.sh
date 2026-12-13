# Inside the pinned Hopper image, run saved models on the sealed prompts.
set -euo pipefail
quiz=$1
adapters=$2
out=$3
mkdir "$out"
python -m competition.glimmer_repair.wording_control.quiz "$quiz"
for arm in base balanced_new-{vanilla,paired}-41 balanced_new-{vanilla,paired}-42 balanced_new-{vanilla,paired}-43; do
    echo "Starting $arm"
    options=()
    if [[ "$arm" != base ]]; then
        options=(--adapter "$adapters/$arm")
    fi
    python -u -m competition.glimmer_repair.muse.predict "$quiz/prompts.jsonl" "$out/$arm.jsonl" "${options[@]}"
    python -m competition.glimmer_repair.wording_control.quiz "$quiz" --predictions "$out/$arm.jsonl" > "$out/$arm-score.json"
    echo "Scored $arm"
done
