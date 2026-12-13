"""Stress every passing short query over a wider, explicitly finite alphabet."""

import argparse
import hashlib
import json
import sqlite3
import sys
import tempfile
from array import array
from pathlib import Path

from .....evaluate import unwrap
from ...witness.scope_score import read
from .. import design
from ..clarify.transfer import design as transfer
from ..crossover import design as swap
from ..language import projection
from ..variety import design as variety
from . import core

ROOT = Path(__file__).resolve().parents[1]
CENTERS = (
    450,
    870,
    1200,
    1700,
    1740,
    2400,
    3000,
    3100,
    3200,
    4800,
    5100,
    6200,
    8000,
    9600,
    12000,
    19200,
    38400,
    75000,
    90000,
    1000000,
)
PRICES = sorted(set(range(1, 257)) | {m + d for n in CENTERS for m in (n // 2, n, 2 * n) for d in (-1, 0, 1)})
STUDIES = ("policy", "crossover", "variety", "transfer")


def passing(study):
    relative = {"policy": ".", "crossover": "crossover", "variety": "variety", "transfer": "clarify/transfer"}[study]
    folder = ROOT / relative / "results"
    report = json.loads((folder / "report.json").read_text())
    if study == "policy":
        report = report["models"]
    rules = {"policy": design.QUIZ, "crossover": swap.RULES, "variety": variety.QUIZ, "transfer": transfer.RULES}[
        study
    ]
    for name, model in report.items():
        if study == "policy" and "projection" not in name:
            continue
        if study in ("policy", "variety"):
            seed = name.split("-")[-1] if name not in ("base", "selected", "base-projection") else "41"
            label = (
                name.split("-")[0]
                if name in ("projection-" + seed, "variety-" + seed)
                and (study == "policy" or name.startswith("variety"))
                else name
            )
            path = folder / seed / (label + ".jsonl")
        else:
            path = folder / (name + ".jsonl")
        for row in read(path):
            key = row["id"]
            if not key.startswith(
                {"policy": "policy/", "crossover": "projection/", "variety": "fresh/", "transfer": "transfer/"}[study]
            ):
                continue
            _, version, m, j, w = key.split("/")
            detail = (
                model["outcomes"][f"transfer/0/{m}/{j}/{w}"][version] if study == "transfer" else model["details"][key]
            )
            if detail["passed"]:
                reference = f"SELECT {rules[int(j)][-1]} FROM {design.MODES[int(m)]}"
                yield name, key, reference, unwrap(row["output"])


class Grid:
    def __init__(self, types, values):
        self.index = {t: i for i, t in enumerate(types)}
        self.values = values

    def __getitem__(self, pair):
        a, b = pair
        return self.values[self.index[a] * len(self.index) + self.index[b]]


def cached(root, files, types, expr):
    identity = json.dumps([sqlite3.sqlite_version, types, expr, Path(core.__file__).read_text()])
    path = root / hashlib.sha256(identity.encode()).hexdigest()
    if not path.exists():
        table = core.matrix(files, expr)
        raw = array("q", (table[a, b] for a in types for b in types))
        if sys.byteorder != "little":
            raw.byteswap()
        blob = raw.tobytes()
        with tempfile.NamedTemporaryFile(dir=root, delete=False) as tmp:
            tmp.write(hashlib.sha256(blob).digest() + blob)
        Path(tmp.name).replace(path)
    data = path.read_bytes()
    if len(data) != 32 + 8 * len(types) ** 2 or data[:32] != hashlib.sha256(data[32:]).digest():
        raise ValueError("Corrupt local cache")
    raw = array("q")
    raw.frombytes(data[32:])
    if sys.byteorder != "little":
        raw.byteswap()
    return Grid(types, raw)


def run(study, cache, prices):
    cache.mkdir(parents=True, exist_ok=True)
    types = core.alphabet(prices)
    rows = list(passing(study))
    pairs = list(dict.fromkeys((a, b) for _, _, a, b in rows))
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        files = list(core.blocks(root, types))

        def values(sql):
            mode, expr = projection(core.SCHEMA, sql)
            return mode, cached(cache, files, types, expr)

        for i, (a, b) in enumerate(pairs):
            sys.stderr.write(f"{study} {i + 1}/{len(pairs)}\n")
            try:
                left, right = values(a), values(b)
            except ValueError as exc:
                results.append({"status": "unsupported", "reason": str(exc)})
                continue
            groups = core.distinguish(types, left, right)
            if groups:
                witness = core.replay(root / f"witness-{i}.sqlite", groups, a, b)
                results.append({"status": "different", "witness": witness})
            else:
                same = left[0] == right[0] and left[1].values == right[1].values
                results.append({"status": "equal", "same_route_and_contributions": same})
    return {
        "study": study,
        "prices": prices,
        "ordered_types": len(types) ** 2,
        "comparisons": [{"reference": a, "prediction": b, **r} for (a, b), r in zip(pairs, results, strict=True)],
        "passing": [{"model": n, "question": k, "comparison": pairs.index((a, b))} for n, k, a, b in rows],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=STUDIES)
    parser.add_argument("cache", type=Path)
    args = parser.parse_args()
    sys.stdout.write(json.dumps(run(args.study, args.cache, PRICES), indent=2, allow_nan=False) + "\n")
