"""Replay the exact vote and any numerical reply for all 80 recorded panel questions."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .probe import choose, retain, signatures, winner
from .score import load

HERE = Path(__file__).resolve().parent


def build(study):
    saved = json.loads((HERE / "results" / (study + ".json")).read_text())
    texts, candidates, _, report = load(study)

    def one(k):
        row = saved["details"][k]
        sql = {n: rows[k] for n, rows in candidates.items()}
        examples, votes = signatures(texts[k], sql)
        i = choose(votes)
        if i is None or [list(x) for x in examples[i]] != row["example"]["attempts"]:
            raise ValueError("Unexpected example")
        options = {str(v[i]): winner(retain(votes, i, v[i]), sql) for v in votes.values()}
        if winner(votes, sql) != row["vote"] or options.get(str(row["example"]["reply"])) != row["active"]:
            # SQLite may render an integer-valued float with a decimal suffix.
            actual = winner(retain(votes, i, row["example"]["reply"]), sql)
            if actual != row["active"] or winner(votes, sql) != row["vote"]:
                raise ValueError("Selection changed")
        return {
            "question": texts[k],
            "example": row["example"],
            "vote": row["vote"],
            "active": row["active"],
            "options": options,
            "sql": sql,
            "correct": {n: report[n]["details"][k]["counts"].get("correct", 0) for n in sql},
        }

    with ThreadPoolExecutor(max_workers=4) as pool:
        return dict(zip(texts, pool.map(one, texts), strict=True))


def render(dest):
    rows = {study + "/" + k: v for study in ("variety", "crossover") for k, v in build(study).items()}
    main = rows["variety/fresh/0/1/0/1"]
    if main["example"]["reply"] != 95 or main["correct"][main["vote"]] != 1 or main["correct"][main["active"]] != 20:
        raise ValueError("Featured example changed")
    payload = json.dumps(rows, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")
    dest.write_text((HERE / "demo.html").read_text().replace("/*DATA*/null", payload))


if __name__ == "__main__":
    render(Path(sys.argv[1]))
