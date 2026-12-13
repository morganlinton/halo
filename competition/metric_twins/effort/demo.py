"""Render a private, offline example of a coding effort decision."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .trials import compare, demo, winners


def build(out):
    rows = demo()
    cases = {}
    for attempts in (1, 2):
        for deadline in (None, 30, 60, 120):
            summary = compare(rows, attempts, deadline)
            cases[f"{attempts}-{deadline or 0}"] = {
                "rows": [{"name": " / ".join(k), **v} for k, v in summary.items()],
                "winners": {
                    str(floor): [" / ".join(k) for k in winners(summary, floor)] for floor in range(50, 101, 10)
                },
            }
    payload = json.dumps({"cases": cases, "attempts": [asdict(r) for r in rows]}).replace("<", "\\u003c")
    out.write_text(Path(__file__).with_name("demo.html").read_text().replace("/*DATA*/null", payload))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    build(parser.parse_args().out)
