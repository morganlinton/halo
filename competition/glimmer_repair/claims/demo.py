"""An offline blind review of the locked quiz, with the receipts behind each verdict."""

import json
import sys
from pathlib import Path

from .check_receipts import parse
from .score import grade, read


def build(key, files):
    tasks = read(key)
    records = {}
    summaries = []
    for name, path in files.items():
        rows = read(path)
        for mode in ("free", "direct"):
            stats = grade(tasks, rows, mode)
            if stats["missing"]:
                raise ValueError("Incomplete comparison")
            title = name + " · " + mode
            summaries.append(
                [
                    title,
                    stats["correct"],
                    len(stats["complete"]),
                    stats["false_approval"],
                    stats["missed_approval"],
                    stats["invalid"],
                ]
            )
            records[title] = {
                r["id"].split("/")[1]: r["output"].strip() if not r["capped"] else "(token limit)"
                for r in rows
                if r["id"].startswith(mode + "/")
            }
    cards = []
    for t in tasks:
        text = t["messages"][0]["content"]
        if parse(text) != (t["label"], t["proof"]):
            raise ValueError(t["id"])
        cards.append(
            {
                "text": text,
                "truth": t["label"],
                "proof": t["proof"],
                "needs": t["needs"],
                "group": t["group"],
                "answers": {k: v[t["id"]] for k, v in records.items()},
            }
        )
    return (
        Path(__file__)
        .with_name("review.html")
        .read_text()
        .replace("/*DATA*/null", json.dumps([cards, summaries]).replace("<", r"\u003c"))
    )


if __name__ == "__main__":
    files = dict(zip(["Original Glimmer", "Halo adapter"], sys.argv[3:], strict=False))
    Path(sys.argv[2]).write_text(build(sys.argv[1], files))
