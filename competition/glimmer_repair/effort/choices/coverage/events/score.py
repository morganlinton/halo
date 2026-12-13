import json
import math
import sys
from collections import defaultdict
from pathlib import Path

from .build import LABELS, records


def read(path):
    rows = {}
    for line in path.read_text().splitlines():
        r = json.loads(line)
        if r["id"] in rows or not all(math.isfinite(r[k]) for k in "NYABCD"):
            raise ValueError(r["id"])
        rows[r["id"]] = r
    expected = {a + "/" + r["id"] for a in ("direct", "event") for s in ("dev", "test") for r in records(s)}
    if rows.keys() != expected:
        raise ValueError("Prediction inventory")
    return rows


def margin(v):
    return v["Y"] - v["N"]


def threshold(pred):
    dev = [(margin(pred["direct/" + r["id"]]), bool(r["code"] & r["target"])) for r in records("dev")]
    options = {0, min(x for x, _ in dev) - 1, *(x for x, _ in dev)}
    return min(options, key=lambda t: (sum((x > t) != y for x, y in dev), abs(t), -t))


def decide(r, pred, mode, t):
    if mode == "event":
        v = pred["event/" + r["id"]]
        code = LABELS.index(max("ABCD", key=v.get))
        return bool(code & r["target"]), code
    return margin(pred["direct/" + r["id"]]) > (t if mode == "calibrated" else 0), None


def evaluate(pred, mode):
    t = threshold(pred)
    return measure(pred, mode, t, records("test"))


def measure(pred, mode, t, data):
    groups = defaultdict(list)
    for r in data:
        groups[r["id"].rsplit("/", 1)[0]].append(r)
    pairs = defaultdict(list)
    false_complete = false_missing = correct = names = 0
    for rows in groups.values():
        gold = set(rows[0]["roster"])
        guess = gold.copy()
        exact = True
        for r in rows:
            expected = bool(r["code"] & r["target"])
            keep, code = decide(r, pred, mode, t)
            names += code == r["code"]
            correct += keep == expected
            exact &= keep == expected
            if expected:
                gold.difference_update(r["ids"])
            if keep:
                guess.difference_update(r["ids"])
        false_complete += bool(gold) and not guess
        false_missing += bool(guess) and not gold
        pairs[rows[0]["domain"]].append((exact, bool(gold) == bool(guess)))

    def passed(i):
        return sorted(k for k, v in pairs.items() if all(x[i] for x in v))

    return {
        "exact": passed(0),
        "decisions": passed(1),
        "false_complete": false_complete,
        "false_missing": false_missing,
        "fields": correct,
        "named": names if mode == "event" else None,
        "threshold": t if mode == "calibrated" else None,
    }


def report(root):
    result = {}
    for name in ["base", *(f"{a}-{s}" for s in (41, 42, 43) for a in ("direct", "event"))]:
        pred = read(root / f"{name}.jsonl")
        result[name] = {m: evaluate(pred, m) for m in ("direct", "calibrated", "event")}
    return result


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), indent=2) + "\n")
