set -eu -o pipefail
phase=$1
cd /workspace
tar -xzf /mnt/twins/input/source.tar.gz
mkdir -p /tmp/glimmer/data /mnt/twins/output
cp /mnt/twins/input/{vanilla,paired,dev}.jsonl /tmp/glimmer/data/
cd /tmp/glimmer/data
sha256sum -c /mnt/twins/input/training.sha256
cd /workspace
nvidia-smi --query-gpu=name,memory.total --format=csv
tools=competition/glimmer_repair/muse
data=/tmp/glimmer/data
results=/mnt/twins/output
if [[ "$phase" == smoke ]]; then
    python3 -u "$tools/train.py" paired 41 "$data" /tmp/glimmer/smoke --smoke
    python3 -u "$tools/predict.py" "$data/dev.jsonl" "$results/dev.jsonl" --adapter /tmp/glimmer/smoke/checkpoint-1
    exit
fi
[[ "$phase" == compare ]]
for seed in 41 42 43; do
    for arm in vanilla paired; do
        name="$arm-$seed"
        path="/tmp/glimmer/$name"
        python3 -u "$tools/train.py" "$arm" "$seed" "$data" "$path" 2>&1 | tee "/tmp/$name.log"
        mkdir -p "$results/$name"
        cp "$path"/checkpoint-8/{adapter_config.json,adapter_model.safetensors,trainer_state.json} "$path.yaml" "/tmp/$name.log" "$results/$name/"
    done
done
cp /mnt/twins/input/quiz.jsonl "$data/"
for name in base vanilla-41 paired-41 vanilla-42 paired-42 vanilla-43 paired-43; do
    args=()
    if [[ "$name" != base ]]; then args=(--adapter "/tmp/glimmer/$name/checkpoint-8"); fi
    python3 -u "$tools/predict.py" "$data/quiz.jsonl" "$results/$name.jsonl" "${args[@]}"
done
for inference_seed in 42 43; do
    for name in base paired-41; do
        args=()
        if [[ "$name" != base ]]; then args=(--adapter "/tmp/glimmer/$name/checkpoint-8"); fi
        python3 -u "$tools/predict.py" "$data/quiz.jsonl" "$results/$name-eval-$inference_seed.jsonl" \
            --seed "$inference_seed" "${args[@]}"
    done
done
