"""Compare fixed adapters on both prompts. Run from the checkout root."""

import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from ..grade import rows
from ..reserved import prepare, verify
from .quiz import GUIDE, build


def run(out, adapters):
    out.mkdir(parents=True)
    weights = verify(adapters)
    (out / "weights.json").write_text(json.dumps(weights, indent=2) + "\n")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        build(root / "new")
        prepare(root / "old")
        old = rows(root / "old/prompts.jsonl")
        for row in old:
            row["messages"][0]["content"] = GUIDE + "\n\n" + row["messages"][0]["content"]
        worked = root / "old/worked.jsonl"
        worked.write_text("".join(json.dumps(r) + "\n" for r in old))

        def infer(label, paths, adapter):
            prompts = []
            for name, path in paths:
                prompts.extend(dict(r, id=name + "/" + r["id"]) for r in rows(path))
            source = root / (label + ".jsonl")
            source.write_text("".join(json.dumps(r) + "\n" for r in prompts))
            # Each block is a multiple of four. Keep the pinned predictor and batch size.
            subprocess.run(
                [
                    "python",
                    "-m",
                    "competition.glimmer_repair.muse.predict",
                    str(source),
                    str(root / "answers.jsonl"),
                    "--seed",
                    "41",
                    *(["--adapter", str(adapter)] if adapter else []),
                ],
                check=True,
            )
            answers = rows(root / "answers.jsonl")
            if [r["id"] for r in answers] != [r["id"] for r in prompts]:
                raise ValueError(label)
            for name, _ in paths:
                with (out / f"{name}-{label}.jsonl").open("x") as f:
                    for r in answers:
                        prefix, key = r["id"].split("/", 1)
                        if prefix == name:
                            print(json.dumps(dict(r, id=key)), file=f)
            (root / "answers.jsonl").unlink()

        fresh = [(mode, root / "new" / (mode + ".jsonl")) for mode in ("plain", "worked")]
        for name in ["base", "vanilla-41", "paired-41", *sorted(set(weights) - {"vanilla-41", "paired-41"})]:
            paths = fresh + ([("original-worked", worked)] if name in ("base", "vanilla-41", "paired-41") else [])
            infer(name, paths, None if name == "base" else adapters / name)
        subprocess.run(["bash", "competition/glimmer_repair/effort/reproduce.sh", str(root / "repeat")], check=True)
        for arm in ("base", "fresh"):
            for file in ("answers.jsonl", "report.json"):
                shutil.copyfile(root / "repeat" / arm / file, out / f"repeat-{arm}-{file}")
        checkpoint = root / "repeat/trained/checkpoint-11"
        for file in ("trainer_state.json", "adapter_config.json"):
            shutil.copyfile(checkpoint / file, out / file)

        (out / "fresh.sha256").write_text(
            hashlib.sha256((checkpoint / "adapter_model.safetensors").read_bytes()).hexdigest() + "\n"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("adapters", type=Path)
    args = parser.parse_args()
    run(args.output, args.adapters)
