"""Check a private release candidate on development SQL and a small general probe."""

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path

from ..generate import dump_rows
from .grade import grade, rows
from .key_report import verify
from .workflows import HERE, generate

CONFIG_SHA = "79cfeefbe165ca7da46f727ead60487d99b756ee9048638567258d87771f2683"
TRAINING = HERE / "results/training/vanilla-41"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check_adapter(folder):
    hashes = {
        "adapter_model.safetensors": (TRAINING / "adapter.sha256").read_text().split()[0],
        "adapter_config.json": CONFIG_SHA,
    }
    for name, expected in hashes.items():
        if digest(folder / name) != expected:
            raise ValueError(f"Wrong selected adapter file {name}")
    return hashes


def science_score(expected, outputs):
    if not expected or outputs.keys() != expected.keys():
        raise ValueError("Incomplete science probe")
    missed = sorted(k for k, v in expected.items() if outputs[k].strip() != v)
    return {"total": len(expected), "correct": len(expected) - len(missed), "missed": missed}


def prepare(root):
    from ..release.evaluate import ARC_REVISION, science_questions  # noqa: PLC0415

    if generate(root / "dev", "dev") != json.loads((HERE / "seal.json").read_text())["dev"]:
        raise ValueError("Changed development inputs")
    prompts, answers = science_questions()
    if len(prompts) != 32 or [p["id"] for p in prompts] != list(answers):
        raise ValueError("Unexpected ARC cohort")
    dump_rows(root / "prompts.jsonl", rows(root / "dev/prompts.jsonl") + prompts)
    (root / "probe.json").write_text(json.dumps({"revision": ARC_REVISION, "answers": answers}, indent=2) + "\n")


def summarize(root):
    prompts = rows(root / "prompts.jsonl")
    dev = rows(root / "dev/prompts.jsonl")
    probe = json.loads((root / "probe.json").read_text())
    if prompts[: len(dev)] != dev or [p["id"] for p in prompts[len(dev) :]] != list(probe["answers"]):
        raise ValueError("Prompt order changed")
    return {
        "arc_revision": probe["revision"],
        "prompts_sha256": digest(root / "prompts.jsonl"),
        "scores": score_predictions(root, root, dev, probe),
    }


def score_predictions(source, root, dev, probe):
    prompts = dev + [{"id": key} for key in probe["answers"]]
    result = {}
    for label in ("base", "selected", "retrained"):
        predictions = rows(source / f"{label}.jsonl")
        outputs = verify(prompts, predictions)
        path = root / f"{label}-sql.jsonl"
        dump_rows(path, predictions[: len(dev)])
        archived = rows(HERE / "results/original" / ("base.jsonl" if label == "base" else "vanilla-41.jsonl"))
        result[label] = {
            "sql": grade(root / "dev", path)["summary"],
            "identical_to_archived_sql": sum(a == b for a, b in zip(archived, predictions[: len(dev)], strict=True)),
            "arc": science_score(probe["answers"], {k: outputs[k] for k in probe["answers"]}),
        }
    for label in ("selected", "retrained"):
        before = set(result["base"]["arc"]["missed"])
        after = set(result[label]["arc"]["missed"])
        result[label]["arc"].update(gained=sorted(before - after), lost=sorted(after - before))
    return result


def replay(source):
    """Recompute scores offline from saved predictions and labels, without ARC question text."""
    report = json.loads((source / "report.json").read_text())
    probe = json.loads((source / "probe.json").read_text())
    if probe["revision"] != report["arc_revision"] or len(probe["answers"]) != 32:
        raise ValueError("Changed ARC cohort")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        generate(root / "dev", "dev")
        scores = score_predictions(source, root, rows(root / "dev/prompts.jsonl"), probe)
    if scores != report["scores"]:
        raise ValueError("Replayed scores differ from the archived report")
    return scores


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("verify", "prepare", "score", "replay"))
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    if args.action == "prepare":
        prepare(args.path)
    else:
        value = {"verify": check_adapter, "score": summarize, "replay": replay}[args.action](args.path)
        sys.stdout.write(json.dumps(value, indent=2) + "\n")
