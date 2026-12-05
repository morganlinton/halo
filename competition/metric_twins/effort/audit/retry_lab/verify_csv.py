"""Cross-check the offline calculator against every saved Nested 43 retry decision."""

import argparse
import csv
import io
import json
import math
from pathlib import Path

from .audit_csv import FIELDS, report
from .fixtures import historical


def export(tasks):
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(FIELDS)
    for i, task in enumerate(tasks, 1):
        for j, (ok, cost) in enumerate(task, 1):
            writer.writerow(["starter", i, j, int(ok), cost])
    return stream.getvalue()


def verify(metr, dest=None):
    for cap, name in [(4, "report"), (None, "uncapped")]:
        path = Path(__file__).with_name("results") / (name + ".json")
        records = json.loads(path.read_text())["models"]["nested-43"]["records"]
        groups = (tasks for comparison in historical(metr, cap=cap) for tasks in comparison)
        count = 0
        for i, (tasks, record) in enumerate(zip(groups, records, strict=True)):
            text = export(tasks)
            row = report(io.StringIO(text), 250000)["agents"][0]
            for key, expected in [("equal_task_rescue", record["truth"]), ("pooled_rescue", record["prediction"])]:
                if not math.isclose(row[key], expected[0]) or not math.isclose(
                    row["extra_tokens_per_incoming_task"], expected[1]
                ):
                    raise ValueError(f"Mismatch in {name} decision {i}")
            count += row["decision_changes"]
            if dest and i == 18:
                with (dest / (name + ".csv")).open("x", newline="") as out:
                    out.write(text)
        if len(records) != 120 or count != (0 if cap else 3):
            raise ValueError("Unexpected coverage or decision count")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metr", type=Path)
    parser.add_argument("--export-demo", type=Path, help="Existing folder for the two comparison 10A inputs")
    args = parser.parse_args()
    verify(args.metr, args.export_demo)
