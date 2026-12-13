"""Exploratory two- and three-log coverage, keeping the original one-log scores separate."""

import json
import sys
from itertools import combinations
from pathlib import Path
from statistics import mean


def coverage(report):
    logs = report["designs"]
    a, b = sorted(k for k in logs if k.startswith("designer/"))
    hits = {k: set(v["caught_ids"]) for k, v in logs.items()}
    union = hits[a] | hits[b]
    wrong = {i for i, item in enumerate(report["catalog"]) if item["original"] == "wrong"}
    result = {
        "both": sorted(hits[a] & hits[b]),
        "only": {a: sorted(hits[a] - hits[b]), b: sorted(hits[b] - hits[a])},
        "caught": len(union),
        "missed": sorted(wrong - union),
        "missed_by_every_log": sorted(wrong - set.union(*hits.values())),
    }
    for group in ("random", "search"):
        controls = [v for k, v in hits.items() if k.startswith(group + "/")]
        counts = [len(x | y) for x, y in combinations(controls, 2)]
        result[group] = {"pairs": len(counts), "mean": mean(counts), "low": min(counts), "high": max(counts)}
        triples = [len(x | y | z) for x, y, z in combinations(controls, 3)]
        if triples:
            result[group]["triples"] = {
                "count": len(triples),
                "mean": mean(triples),
                "high": max(triples),
                "all_known": triples.count(len(wrong)),
            }
    return result


if __name__ == "__main__":
    sys.stdout.write(json.dumps(coverage(json.loads(Path(sys.argv[1]).read_text())), indent=2) + "\n")
