"""Count paired successes at fixed installations and replay each saved repair."""

import argparse
import json
from pathlib import Path

from .challenge import sessions
from .practice import ARMS, SEEDS
from .run import digest
from .score import report
from .verify import RESULTS, check
from .world import TOOLS, parse


def paired(rows):
    counts = [
        sum(all(rows[f"{2 * i + d:02}-{ab}"]["verified"] for d in (0, 1)) for ab in ("00", "01", "10", "11"))
        for i in range(8)
    ]
    return {"by_context": counts, "both": sum(counts), "all_eight": counts.count(4)}


def targeting(path, rows):
    states = sessions()
    edits = {k: [] for k in states}
    for line in path.read_text().splitlines():
        r = json.loads(line)
        action = parse(r["action"])[1]
        if action.startswith("EDIT "):
            edits[r["id"]].append(action.split()[1])
    result = {}
    for k, s in states.items():
        needed = {n for n, b in zip(TOOLS, s.bits(), strict=True) if b == "1"}
        result[k] = {"verified": rows[k]["verified"] and set(edits[k]) == needed}
    return {"verified_exact_tools": sum(r["verified"] for r in result.values()), **paired(result)}


def main(record, root):
    for name in ["base", *(f"{arm}-{seed}" for seed in SEEDS for arm in ARMS)]:
        path = root / (name + ".jsonl")
        if digest(path) != path.with_suffix(".complete").read_text().strip():
            raise ValueError("Trace mismatch")
        r = report(path, independent=True, factory=sessions)
        del r["totals"]["transfer"]
        r["pairs"] = paired(r["records"])
        r["targeted"] = targeting(path, r["records"])
        check(path.with_suffix(".json"), r, record)
        print(name, r["pairs"], r["totals"], flush=True)  # noqa: T201


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true")
    parser.add_argument("--root", type=Path, default=RESULTS / "challenge")
    args = parser.parse_args()
    main(args.record, args.root)
