"""Apply the same last-triple reader to both models, with no reference access during routing."""

import json
import re
import sys
from pathlib import Path

from ..score import read
from .data import build
from .score import parse, score
from .transfer import quiz


def relaxed(row):
    matches = re.findall(r"(?<![\w.-])(-?\d+)\s+(-?\d+)\s+(CAUGHT|MISSED)\b", row["output"].upper())
    return {**row, "output": " ".join(matches[-1])} if matches else row


def choose(first, long):
    value = parse(first)
    if value and value[2] == "CAUGHT" and value[0] != value[1]:
        return first, False
    return {**long, "id": first["id"], "tokens": first["tokens"] + long["tokens"]}, True


def replay(folder, tasks):
    rows = {name: read(folder / (name + ".jsonl")) for name in ("base", "trained")}
    result = {}
    for policy in ("strict", "last"):
        source = {m: [relaxed(r) if policy == "last" else r for r in v] for m, v in rows.items()}
        fallback = {r["id"].split("/")[1]: r for r in source["base"] if r["id"].startswith("free/")}
        scores = {}
        for model, replies in source.items():
            for mode in ("direct", "free"):
                scores[model + "_" + mode] = score(tasks, replies, mode)
            route = []
            retries = []
            for first in replies:
                mode, key = first["id"].split("/")
                if mode != "direct":
                    continue
                chosen, retry = choose(first, fallback[key])
                route.append(chosen)
                if retry:
                    retries.append(key)
            scores[model + "_first"] = {**score(tasks, route, "direct"), "retries": retries}
        result[policy] = scores
    return result


if __name__ == "__main__":
    sys.stdout.write(
        json.dumps(
            replay(Path(sys.argv[1]), quiz() if "--transfer" in sys.argv else build(False)), sort_keys=True, indent=2
        )
        + "\n"
    )
