"""Check local contest artifacts and report outstanding publication fields offline."""

import argparse
import json
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZipFile

import yaml

from ..spending import fingerprint
from .rehearse import check_adapter, digest
from .reserved import prepare
from .stage import LICENSE_SHA
from .workflows import HERE


def hashes(path):
    entries = {}
    for line in path.read_text().splitlines():
        value, name = line.split(maxsplit=1)
        if name in entries:
            raise ValueError(f"Repeated checksum for {name}")
        entries[name] = value
    return entries


def verify_archive(folder):
    with tempfile.TemporaryDirectory() as tmp, ZipFile(folder / "fixtures.zip") as archive:
        root = Path(tmp) / "expected"
        prepare(root)
        expected = sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())
        if sorted(archive.namelist()) != expected:
            raise ValueError("Unexpected or missing archive members")
        copy = Path(tmp) / "actual"
        for name in expected:
            path = copy / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(archive.read(name))
        if fingerprint(copy, "test") != json.loads((HERE / "seal.json").read_text())["test"]:
            raise ValueError("Archived tasks or logical database contents changed")
        for prompts in (folder / "prompts.jsonl", copy / "prompts.jsonl"):
            if digest(prompts) != digest(root / "prompts.jsonl"):
                raise ValueError("Evaluation prompts changed")


def verify_files(root):
    required = {
        "model/adapter_config.json",
        "model/adapter_model.safetensors",
        "training/vanilla.jsonl",
        "training/paired.jsonl",
        "evaluation/prompts.jsonl",
        "evaluation/fixtures.zip",
    }
    for folder in ("model", "training", "evaluation"):
        required.update((folder + "/LICENSE", folder + "/README.md"))
    paths = list(root.rglob("*"))
    if any(p.is_symlink() for p in paths):
        raise ValueError("Unexpected symlink in package")
    actual = {p.relative_to(root).as_posix() for p in paths if p.is_file()}
    expected = hashes(root / "SHA256SUMS")
    if actual != required | {"SHA256SUMS"} or set(expected) != required:
        raise ValueError("Package inventory differs from the release layout")
    for name, value in expected.items():
        if digest(root / name) != value:
            raise ValueError(f"Checksum mismatch for {name}")
    check_adapter(root / "model")
    training = hashes(HERE / "inputs.sha256")
    for name in ("vanilla.jsonl", "paired.jsonl"):
        if expected["training/" + name] != training[name]:
            raise ValueError(f"Training data changed in {name}")
    for folder in ("model", "training", "evaluation"):
        if expected[folder + "/LICENSE"] != LICENSE_SHA:
            raise ValueError(f"License changed in {folder}")
        card = (root / folder / "README.md").read_text()
        if "White Circle Halo Competition" not in card or card != (HERE / "cards" / (folder + ".md")).read_text():
            raise ValueError(f"Check competition attribution and card source for {folder}")
    verify_archive(root / "evaluation")


def destination(value, hosts):
    url = urlsplit(value)
    return (
        url.scheme == "https"
        and url.hostname in hosts
        and not url.username
        and not url.password
        and bool(url.path.strip("/"))
        and not any(c.isspace() for c in value)
    )


def outstanding(manifest):
    ft = manifest["finetune"]
    pending = []
    for key in ("checkpoint", "dataset", "eval_data"):
        value = ft[key]
        parts = value.split("/")
        hub_id = len(parts) == 2 and all(s and all(c.isalnum() or c in ".-_" for c in s) for s in parts)
        if not (hub_id or destination(value, {"huggingface.co"})):
            pending.append("finetune." + key)
    if not destination(ft["post"], {"x.com", "www.x.com", "twitter.com"}):
        pending.append("finetune.post")
    if not destination(manifest["writeup"], {"huggingface.co", "lovable.dev"}) and not (
        (urlsplit(manifest["writeup"]).hostname or "").endswith((".hf.space", ".lovable.app"))
        and manifest["writeup"].startswith("https://")
    ):
        pending.append("writeup")
    if manifest["partner_tracks"] and not manifest["partner"]["url"]:
        pending.append("partner.url (check supporting evidence)")
    if not manifest["final_review"]:
        pending.append("final_review (requires participant review)")
    return pending


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    verify_files(args.package)
    manifest = yaml.safe_load((HERE.parents[1] / "submission.yaml").read_text())
    pending = outstanding(manifest)
    if "/path/to/" in manifest["run"]["command"] or "/path/to/" in manifest["finetune"]["eval_command"]:
        pending.append("replace local checkpoint placeholders or document the public download path")
    for folder in ("model", "training", "evaluation"):
        if "private " in (args.package / folder / "README.md").read_text().lower():
            pending.append(f"review private wording in {folder} card")
    sys.stdout.write(
        json.dumps({"local_files": "verified", "review": pending, "public_access_checked": False}, indent=2) + "\n"
    )
    sys.exit(1 if pending else 0)
