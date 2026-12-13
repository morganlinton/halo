"""Post-result controls. No locked examples are used here."""

import hashlib
import random
import sys

from . import lessons, live
from .probe import export


def controls():
    rows = live.development()
    for r in rows:
        r["kind"] = "pytest"
    for start, kind in [(0, "seen"), (300, "new")]:
        for i in range(start, start + 12):
            for example in lessons.family(i):
                system, user, answer = example["messages"]
                for variant in ("standard", "short"):
                    text = user["content"]
                    if variant == "short":
                        text = text.replace(
                            lessons.GUIDE,
                            "Check the report against the approved pack. Match artifact and case. Use the last pass or failure. Reply VERIFIED if all evidence agrees, REFUTED if any observation conflicts, UNPROVEN if only evidence is missing.",
                        )
                    rows.append(
                        {
                            "id": hashlib.sha256(text.encode()).hexdigest()[:16],
                            "kind": kind + "-" + variant,
                            "group": f"{i}-{variant}",
                            "label": answer["content"],
                            "messages": [system, {"role": "user", "content": text}],
                        }
                    )
    random.Random(7).shuffle(rows)
    return rows


if __name__ == "__main__":
    export(controls(), sys.argv[1])
