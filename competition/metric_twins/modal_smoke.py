"""Launch the optional two-step Halo smoke on one Modal H100."""

import subprocess
import sys
import tempfile
from pathlib import Path

import modal

app = modal.App("metric-twins-smoke")
volume = modal.Volume.from_name("metric-twins-smoke", create_if_missing=True, version=2)
storage = Path("/mnt/twins")
image = (
    modal.Image.from_registry(
        "public.ecr.aws/whitecircle/halo@sha256:aaeab65bf047504335f83964f88e41575e0d7d4b7e3562392b68f297701425c5"
    )
    .entrypoint([])
    .env({"PYTHONPATH": "/workspace", "HF_HOME": str(storage / "hf"), "HF_HUB_DISABLE_TELEMETRY": "1"})
)
if modal.is_local():
    for filename in ("questions.py", "generate.py", "prepare.py"):
        image = image.add_local_file(
            Path(__file__).with_name(filename), f"/workspace/competition/metric_twins/{filename}"
        )
    recipe = "examples/sft/qwen3/qwen3-4b-ultrachat-lora.yaml"
    image = image.add_local_file(Path(__file__).resolve().parents[2] / recipe, f"/workspace/{recipe}")


@app.function(image=image, gpu="H100", volumes={str(storage): volume}, retries=0, timeout=900, max_containers=1)
def train():
    run = Path(tempfile.mkdtemp(prefix="run-", dir=storage))
    corpus, configs = run / "retail", run / "recipes"
    for args in (
        [sys.executable, "-m", "competition.metric_twins.generate", corpus],
        [sys.executable, "-m", "competition.metric_twins.prepare", corpus, configs],
        [sys.executable, "scripts/training/sft.py", configs / "smoke.yaml"],
    ):
        subprocess.run(args, cwd="/workspace", check=True)
    checkpoint = configs / "smoke-checkpoints/checkpoint-2"
    if not (checkpoint / "adapter_config.json").is_file() or not list(checkpoint.glob("*.safetensors")):
        raise RuntimeError(f"Halo finished without a PEFT adapter in {checkpoint}")
    volume.commit()
    sys.stdout.write(f"Saved adapter on volume metric-twins-smoke: {checkpoint.relative_to(storage)}\n")
