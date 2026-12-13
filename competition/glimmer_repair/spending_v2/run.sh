# Run inside the pinned Halo image from the checkout root.
set -eu -o pipefail
input=$1
output=$2
scratch=$3
styles=("${4:-uniform}" "${5:-varied}")
mkdir -p "$scratch" "$output"
for style in "${styles[@]}"; do
    mkdir -p "$scratch/data/$style"
    cp "$input/$style/"{vanilla,paired}.jsonl "$scratch/data/$style/"
done
(cd "$scratch/data" && sha256sum -c "$input/training.sha256")
nvidia-smi --query-gpu=name,memory.total --format=csv
tools=competition/glimmer_repair/muse
for seed in 41 42 43; do
    for style in "${styles[@]}"; do
        for arm in vanilla paired; do
            name="$style-$arm-$seed"
            dir="$scratch/$name"
            python3 -u "$tools/train.py" "$arm" "$seed" "$scratch/data/$style" "$dir" 2>&1 | tee "$dir.log"
            mkdir -p "$output/$name"
            cp "$dir"/checkpoint-8/{adapter_config.json,adapter_model.safetensors,trainer_state.json} \
                "$dir.yaml" "$dir.log" "$output/$name/"
        done
    done
done
cp "$input/quiz.jsonl" "$scratch/"
(cd "$scratch" && sha256sum -c "$input/quiz.sha256")
python3 -u "$tools/predict.py" "$scratch/quiz.jsonl" "$output/base.jsonl"
for seed in 41 42 43; do
    for style in "${styles[@]}"; do
        for arm in vanilla paired; do
            name="$style-$arm-$seed"
            python3 -u "$tools/predict.py" "$scratch/quiz.jsonl" "$output/$name.jsonl" --adapter "$scratch/$name/checkpoint-8"
        done
    done
done
