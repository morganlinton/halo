"""Build a self-contained comparison from two saved sets of predictions."""

import base64
import json
import sys
import tempfile
from pathlib import Path

from .....evaluate import equivalent, execute, grade, reference, unwrap
from .design import FOUR, SIX, history
from .score import archive, sources, w


def build(dest):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "quiz"
        w.generate(root, "test")
        data = {"logs": {}, "questions": []}
        predictions = {}
        for name in ("plain/base", "plain/vanilla-41"):
            tasks, predictions[name] = archive.load(root, dict(sources())[name], "test")
        paths = []
        for name, pattern, extra in (
            ("Easy", ((1, 1),) * 3, False),
            ("Four", FOUR, False),
            ("Six", SIX, False),
            ("Ten", SIX, True),
        ):
            path = root / (name + ".sqlite")
            rows = history("zephyr-1", pattern, extra)
            w.write_db(path, "campaign", rows)
            paths.append(path)
            data["logs"][name] = {"rows": rows, "file": base64.b64encode(path.read_bytes()).decode()}
        for t in sorted(tasks, key=lambda x: (w.TOPICS.index(x["topic"]), x["id"])):
            if t["group"] != "test-campaign-0":
                continue
            gold = [reference(p, t["sql"]) for p in paths]
            answers = []
            for pred in predictions.values():
                raw = pred[t["id"]]
                actual = execute(paths, unwrap(raw))
                checks = [
                    {"result": a, "pass": "error" not in a and equivalent(a, b, False)}
                    for a, b in zip(actual, gold, strict=True)
                ]
                answers.append({"sql": raw, "checks": checks, "original": grade(root, t, raw)[0]})
            data["questions"].append(
                {
                    "title": t["topic"] + " " + str(int(t["id"][-1]) + 1),
                    "question": t["question"],
                    "gold": gold,
                    "sql": t["sql"],
                    "answers": answers,
                }
            )
        data["schema"] = w.schema("campaign")[0]
        template = Path(__file__).with_name("demo.html").read_text()
        dest.write_text(template.replace("/*DATA*/null", json.dumps(data, allow_nan=False).replace("<", "\\u003c")))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
