"""Replay a deliberately targeted follow-up log separately from the blind comparison."""

import json
import sys
import tempfile
from pathlib import Path

from ....evaluate import equivalent, execute
from .measure import materialize


def score(report, filename, known):
    rows = json.loads(Path(__file__).with_name(filename).read_text())
    caught, new, failed = [], [], []
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "followup.sqlite"
        gold = materialize(path, rows)
        for i, item in enumerate(report["catalog"]):
            if item["original"] == "invalid":
                continue
            answer = execute([path], item["sql"])[0]
            if "error" in answer:
                failed.append(i)
            elif not equivalent(answer, gold[item["question"]], False):
                (caught if item["original"] == "wrong" else new).append(i)
    return {
        "caught": caught,
        "additional": sorted(set(caught) - known),
        "combined": len(known.union(caught)),
        "previously_passing": new,
        "execution_failures": failed,
    }


def replay(report):
    known = set(report["designs"]["designer/deepseek-flash"]["caught_ids"])
    result = score(report, "repair.json", known)
    result["empty_groups"] = score(report, "empty-groups.json", known.union(result["caught"]))
    return result


if __name__ == "__main__":
    sys.stdout.write(json.dumps(replay(json.loads(Path(sys.argv[1]).read_text())), indent=2) + "\n")
