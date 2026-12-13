"""Fetch or verify the selected LoRA, then call the original Glimmer evaluator."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from .rehearse import check_adapter
from .workflows import HERE

MODEL = "morganlinton/metric-twins-sql-glimmer-30b"


def selected(value):
    if value == "selected":
        from huggingface_hub import snapshot_download  # noqa: PLC0415

        value = snapshot_download(
            repo_id=MODEL,
            token=False,
            allow_patterns=["adapter_config.json", "adapter_model.safetensors"],
        )
    path = Path(value).resolve(strict=True)
    check_adapter(path)
    return path


def score(paired, output, adapter, seed):
    if output.exists():
        raise FileExistsError("Choose a fresh MT_OUTPUT directory")
    if output.resolve().is_relative_to(Path.cwd().resolve()):
        raise ValueError("Write results outside the checkout")
    if paired:
        folder = selected(adapter or "selected")
        subprocess.run(["bash", str(HERE / "score_selected.sh"), str(output), str(folder)], check=True)
        paths = [output / f"{arm}-{n}" for n in (41, 42, 43) for arm in ("base", "selected")]
    else:
        model = ["--adapter", str(selected(adapter))] if adapter else ["--base"]
        subprocess.run(
            [sys.executable, "-m", "competition.metric_twins.effort.reserved", str(output), "--seed", str(seed), *model],
            check=True,
        )
        paths = [output]
    counts = [json.loads((p / "report.json").read_text())["summary"]["answerable_pair_accuracy"] for p in paths]
    if any(count["total"] != 24 for count in counts):
        raise ValueError("Expected the complete frozen evaluation")
    scores = [count["correct"] for count in counts]
    result = {"metric": "pairs correct", "out_of": 24, "output": str(output)}
    if paired:
        result.update(seeds=[41, 42, 43], baseline=scores[::2], trained=scores[1::2])
    else:
        result.update(seed=seed, model="selected" if adapter else "base", score=scores[0])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paired", action="store_true")
    args = parser.parse_args()
    root = os.environ.get("MT_OUTPUT") or str(Path(tempfile.mkdtemp(prefix="metric-twins-")) / "scores")
    result = score(args.paired, Path(root).resolve(), os.getenv("MT_ADAPTER"), int(os.getenv("MT_SEED", "41")))
    sys.stdout.write(json.dumps(result) + "\n")
