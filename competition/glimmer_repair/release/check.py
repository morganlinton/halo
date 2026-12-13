"""Read-only local release checks. Public access and participant review remain manual."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def structure(template, actual, path=""):
    if path == "/extra":
        if not isinstance(actual, dict) or not all(isinstance(v, str) for v in actual.values()):
            raise ValueError("Expected string-valued extra fields")
        return
    if template is not None and type(actual) is not type(template):
        raise ValueError(f"Wrong type at {path}")
    if isinstance(template, dict):
        if set(template) != set(actual):
            raise ValueError(f"Unexpected or missing keys at {path}")
        for key, value in template.items():
            structure(value, actual[key], path + "/" + key)


def package(root):
    recorded = set()
    for line in (root / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        path = root / name
        if not path.resolve().is_relative_to(root.resolve()) or name in recorded or path.is_symlink():
            raise ValueError("Invalid checksum entry")
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"Changed release file {name}")
        recorded.add(name)
    required = {
        "model/adapter_model.safetensors",
        "model/adapter_config.json",
        "model/README.md",
        "dataset/README.md",
        "space/index.html",
        "space/README.md",
    }
    if not required <= recorded:
        raise ValueError("Incomplete release checksums")
    if (root / "space/index.html").read_bytes() != Path(__file__).with_name("space").joinpath(
        "index.html"
    ).read_bytes():
        raise ValueError("Staged writeup differs from source")
    return len(recorded)


def check(root, tip):
    manifest = yaml.safe_load((ROOT / "competition/submission.yaml").read_text())
    template = yaml.safe_load(git("show", tip + ":competition/submission.yaml"))
    structure(template, manifest)
    if manifest["schema"] != template["schema"] or manifest["track"] != "ft-meta":
        raise ValueError("Wrong schema or track")
    base = manifest["base_commit"]
    for ref in ("HEAD", tip):
        git("merge-base", "--is-ancestor", base, ref)
    for point in manifest["result"]["points"]:
        if set(point) != {"label", "baseline", "value"} or any(
            type(point[k]) not in (float, int) for k in ("baseline", "value")
        ):
            raise ValueError("Invalid measured point")
    for name in [
        *manifest["artifacts"],
        manifest["run"]["config"],
        manifest["finetune"]["recipe"],
        manifest["finetune"]["dataset_code"],
    ]:
        if not (ROOT / name).exists():
            raise ValueError(f"Missing {name}")
    ids = git("rev-list", "--objects", "--no-object-names", base + "..HEAD")
    objects = subprocess.check_output(
        ["git", "cat-file", "--batch-check=%(objecttype) %(objectsize)"], cwd=ROOT, input=ids + "\n", text=True
    )
    sizes = [int(line.split()[1]) for line in objects.splitlines() if line.startswith("blob ")]
    if max(sizes, default=0) > 10000000 or sum(sizes) >= 100000000:
        raise ValueError("Competition file budget exceeded")
    pending = [
        f"finetune.{k}"
        for k in ("checkpoint", "dataset", "eval_data", "post")
        if not manifest["finetune"][k].startswith("https://")
    ]
    if not manifest["writeup"].startswith("https://"):
        pending.append("writeup")
    if manifest["run"]["minutes"] is None:
        pending.append("run.minutes")
    if "public" not in git("remote").splitlines():
        pending.append("public fork remote")
    if not manifest["final_review"]:
        pending.append("participant review of section 7")
    return {
        "revision": git("rev-parse", "HEAD"),
        "history_bytes": sum(sizes),
        "largest_blob": max(sizes, default=0),
        "checked_package_files": package(root),
        "pending": pending,
        "manual_checks": [
            "public access and links",
            "team, reuse and licenses",
            "secret scan and optional trajectories",
            "fork, App and final branch",
            "clean reproduction and release approval",
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("package", type=Path)
    parser.add_argument("--tip", default="halo/competition")
    args = parser.parse_args()
    sys.stdout.write(json.dumps(check(args.package, args.tip), indent=2) + "\n")
