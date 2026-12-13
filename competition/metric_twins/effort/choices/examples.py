"""Post hoc format control. Use the same examples for every model."""

import argparse
from pathlib import Path

from .build import encode
from .score import read

EXAMPLES = """
Examples of the required output
If A scores 82 percent and B scores 40 percent, return A 82.00 40.00
If A scores 12 and B scores 19, return B 12.00 19.00
Only for equal scores such as 8 and 8 return T 8.00 8.00
For unidentifiable item overlap return LINK. For an unidentified intervention effect return DESIGN.
Use the actual evidence below. Percentages range from 0 to 100.
"""


def add(root):
    rows = read(root / "strong.jsonl")
    for row in rows:
        turn = row["messages"][-1]
        rules, evidence = turn["content"].split("\n", 2)[1:]
        turn["content"] = turn["content"].split("\n", 1)[0] + "\n" + rules + "\n" + EXAMPLES + evidence
    (root / "examples.jsonl").write_bytes(encode(rows))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    add(p.parse_args().root)
