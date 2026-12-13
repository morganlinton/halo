"""Rebuild the offline receipt demo from the archived quiz and three saved prediction files."""

import argparse
import json
import re
from pathlib import Path

from ..evaluate import execute, reference, unwrap
from ..spending import fingerprint

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "wording_pilot"
MODELS = {"Original Glimmer": "base", "Regular": "balanced_new-vanilla-41", "Twins": "balanced_new-paired-41"}


def build(root):
    if fingerprint(root, "test") != json.loads((PILOT / "seal.json").read_text())["test"]:
        raise ValueError("Unexpected historical quiz")
    outputs = {
        name: {
            r["id"]: unwrap(r["output"])
            for r in map(json.loads, (PILOT / "results" / (file + ".jsonl")).read_text().splitlines())
        }
        for name, file in MODELS.items()
    }
    tasks = {t["id"]: t for t in map(json.loads, (root / "test.jsonl").read_text().splitlines())}
    data = {}
    for index in ("009", "002"):
        pair = [tasks[f"wording-test-{index}-{side}"] for side in range(2)]
        t = pair[0]
        contract = t["contract"]
        product = contract["product"]
        fixtures = []
        for path in t["fixtures"]:
            db = root / path
            projection = (
                t["sql"].split(") SELECT COALESCE")[0]
                + ") SELECT ticket,day,product,cents FROM period ORDER BY day,ticket,product,cents"
            )
            rows = reference(db, projection)["rows"]
            rows = [r for r in rows if contract["start_inclusive"] <= r[1] < contract["end_exclusive"]]
            ids = {r[0] for r in rows if r[2] == product}
            rows = [r for r in rows if r[0] in ids]
            questions = []
            for side, task in enumerate(pair):
                gold = reference(db, task["sql"])["rows"][0][0]
                if sum(r[3] for r in rows if side or r[2] == product) != gold:
                    raise ValueError("Displayed lines disagree with reference")
                answers = {}
                for name, pred in outputs.items():
                    sql = pred[task["id"]]
                    result = execute([db], sql)[0]
                    answers[name] = {"sql": sql, "value": result["rows"][0][0] if "rows" in result else None}
                questions.append({"text": task["question"], "gold": gold, "answers": answers})
            fixtures.append({"name": db.stem, "rows": rows, "questions": questions})
        data[product] = fixtures
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("historical_quiz", type=Path)
    args = parser.parse_args()
    page = HERE / "space/index.html"
    payload = json.dumps(build(args.historical_quiz), ensure_ascii=True).replace("<", "\\u003c")
    html, n = re.subn(
        r'(<script id="receipt-data" type="application/json">).*?(</script>)',
        lambda m: m[1] + payload + m[2],
        page.read_text(),
        flags=re.S,
    )
    if n != 1:
        raise ValueError("Missing or duplicate demo section")
    page.write_text(html)
