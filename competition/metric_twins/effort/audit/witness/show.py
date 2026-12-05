"""Make a standalone inspector for one-log counterexamples."""

import argparse
import json
import tempfile
from pathlib import Path

from ....evaluate import execute
from .measure import materialize, separates, targets, validate
from .repair import replay


def render(report, output, followup=False):
    data = json.loads(report.read_text())
    if followup:
        result = replay(data)
        data["followup"] = result
        for name, filename, outcome in [
            ("targeted follow-up", "repair.json", result),
            ("empty groups", "empty-groups.json", result["empty_groups"]),
        ]:
            rows = json.loads(Path(__file__).with_name(filename).read_text())
            data["designs"][name] = {
                "rows": rows,
                "separated": separates(rows),
                "caught_ids": outcome["caught"],
                "new_ids": outcome["previously_passing"],
            }
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for i, design in enumerate(data["designs"].values()):
            path = Path(tmp) / str(i)
            materialize(path, design["rows"])
            paths.append(path)
            design["questions"] = {t["id"]: t for t in targets(design["rows"])}
            design["rows"] = validate(design["rows"])
            design["actual"] = {}
        if followup:
            item = data["catalog"][73]
            if item["question"] != "routing-0":
                raise ValueError("Expected frozen routing catalog")
            for name, path in zip(data["designs"], paths, strict=True):
                data["designs"][name]["ticket_count"] = execute([path], item["sql"])[0]["rows"][0][0]
        designs = list(data["designs"].values())
        for i, item in enumerate(data["catalog"]):
            selected = [j for j, d in enumerate(designs) if i in d["caught_ids"] + d["new_ids"]]
            for start in range(0, len(selected), 8):
                batch = selected[start : start + 8]
                results = execute([paths[j] for j in batch], item["sql"])
                for j, result in zip(batch, results, strict=True):
                    designs[j]["actual"][i] = result["rows"]
    template = Path(__file__).with_name("show.html").read_text()
    output.write_text(template.replace("/*DATA*/", json.dumps(data).replace("<", r"\u003c")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--followup", action="store_true")
    args = parser.parse_args()
    render(args.report, args.output, args.followup)
