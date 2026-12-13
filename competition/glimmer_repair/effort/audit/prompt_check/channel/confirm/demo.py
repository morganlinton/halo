"""Build the two-panel fallback explorer from actual saved answers and SQLite executions."""

import json
import sys
import tempfile
from pathlib import Path

from .. import route
from ..score import prompts as earlier_prompts
from . import score

HERE = Path(__file__).resolve().parent


def read(p):
    return json.loads(p.read_text())


def panel(fresh, log):
    if fresh:
        root = HERE / "results"
        archive = read(root / "report.json")
        totals = archive["summary"]
        grades = archive["scoring"]
        outputs = {m: score.read(root, m) for m in grades}
        prompts = score.prompts()
        write = score.write
    else:
        root = HERE.parent
        totals = read(root / "routing.json")
        outputs = {m: route.records(root / "results", m, "direct") for m in ("base", "selected")}
        outputs["long"] = route.records(root / "extended", "base", "free")
        grades = {m: v["records"] for m, v in read(root / "results/report.json")["direct"]["models"].items()}
        grades["long"] = read(root / "extended/report.json")["free"]["models"]["base"]["records"]
        prompts = earlier_prompts()
        write = score.prior.write
    texts = {r["id"]: r["messages"][0]["content"] for r in prompts}
    rows = {}
    gold = score.prior.answers(log)
    with tempfile.TemporaryDirectory() as tmp:
        for k in outputs["long"]:
            layout, n, _ = k.split("/")
            path = Path(tmp) / layout
            if not path.exists():
                write(path, layout, log)
            expected = {"columns": 3, "rows": gold[int(n)]}
            row = {"prompt": texts[k], "expected": expected}
            for m in ("base", "selected", "long"):
                r = outputs[m][k]
                checks = grades[m][k] if fresh else grades[m][k][129:]
                if len(checks) != 128:
                    raise ValueError(k)
                grade = "invalid" if "e" in checks else "wrong" if "x" in checks else "correct"
                row[m] = {"sql": r["output"], "tokens": r["tokens"], "grade": grade}
                if m == "long":
                    continue
                actual = score.execute([path], score.unwrap(r["output"]))[0]
                reason = (
                    "error"
                    if "error" in actual
                    else "match"
                    if score.equivalent(actual, expected, False)
                    else "mismatch"
                )
                if (reason != "match") != (k in totals[m]["exact" if fresh else "alternative"]["retry"]):
                    raise ValueError((m, k))
                if fresh and (reason == "error") != (k in totals[m]["execution"]["retry"]):
                    raise ValueError((m, k))
                row[m].update(actual=actual, reason=reason)
            rows[k] = row
    return {"rows": rows, "totals": totals}


def render(dest):
    pool, best = score.prior.panels()
    log = pool[best]
    payload = {"log": log, "first": panel(False, log), "fresh": panel(True, log)}
    template = HERE.joinpath("demo.html").read_text()
    dest.write_text(template.replace("/*DATA*/null", json.dumps(payload, allow_nan=False).replace("<", "\\u003c")))


if __name__ == "__main__":
    render(Path(sys.argv[1]))
