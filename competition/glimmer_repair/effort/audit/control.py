"""Evaluate saved shuffled controls under the exact same four prompt blocks."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from ...evaluate import score
from ..grade import grade, rows
from ..rehearse import CONFIG_SHA, digest
from ..reserved import prepare
from .quiz import GUIDE
from .report import HERE, answers, checked, summarize


def blocks(new, old):
    original = rows(old / "prompts.jsonl")
    worked = json.loads(json.dumps(original))
    for r in worked:
        r["messages"][0]["content"] = GUIDE + "\n\n" + r["messages"][0]["content"]
    return {
        "plain": rows(new / "plain.jsonl"),
        "worked": rows(new / "worked.jsonl"),
        "original": original,
        "original-worked": worked,
    }


def run(folder, adapters):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        new, old = root / "new", root / "old"
        tasks = checked(new)
        prepare(old)
        prompts = blocks(new, old)
        combined = root / "input.jsonl"
        combined.write_text(
            "".join(
                json.dumps(dict(r, id=mode + "/" + r["id"])) + "\n" for mode, group in prompts.items() for r in group
            )
        )
        if adapters:
            folder.mkdir(parents=True)
        report = {}
        for seed in (41, 42, 43):
            name = f"shuffled-{seed}"
            if adapters:
                adapter = adapters / name
                expected = (HERE.parent / "decisions/results" / name / "adapter.sha256").read_text().split()[0]
                if (
                    digest(adapter / "adapter_model.safetensors") != expected
                    or digest(adapter / "adapter_config.json") != CONFIG_SHA
                ):
                    raise ValueError("Changed adapter " + name)
                output = root / (name + ".jsonl")
                subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "competition.glimmer_repair.muse.predict",
                        str(combined),
                        str(output),
                        "--seed",
                        "41",
                        "--adapter",
                        str(adapter),
                    ],
                    check=True,
                )
                predictions = answers(rows(combined), output)
                for mode, group in prompts.items():
                    with (folder / f"{mode}-{name}.jsonl").open("x") as f:
                        for r in group:
                            key = r["id"]
                            f.write(json.dumps({"id": key, "output": predictions[mode + "/" + key]}) + "\n")
            for mode in prompts:
                path = folder / f"{mode}-{name}.jsonl"
                if mode.startswith("original"):
                    result = summarize(rows(old / "test.jsonl"), grade(old, path, "test"))
                else:
                    result = summarize(tasks, score(new, tasks, answers(tasks, path)))
                report.setdefault(mode, {})[name] = result
        return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--adapters", type=Path, help="Generate on GPU first. Omit to replay archived answers on CPU.")
    args = parser.parse_args()
    sys.stdout.write(json.dumps(run(args.folder, args.adapters), indent=2) + "\n")
