"""Score the new arithmetic quiz and replay the frozen downstream selection separately."""

import hashlib
import json
import re
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .....rehearse import science_score
from ....retry_lab.score import answers
from ....witness.scope_score import read
from ..probe import choose, retain, signatures, winner
from ..score import totals
from ..transfer.design import prompts
from . import data


def number(text):
    s = text.strip()
    return int(s) if re.fullmatch(r"[+-]?[0-9]{1,32}", s) else None


def quiz(outputs):
    correct = {}
    invalid = 0
    slices = [0, 0]
    for k, _, expected in data.fresh():
        _, rep, j, m, d, _, _ = k.split("/")
        value = number(outputs[k])
        invalid += value is None
        slices[int(d)] += value == expected
        correct.setdefault((rep, j, m), []).append(value == expected)
    if len(correct) != 64 or any(len(v) != 8 for v in correct.values()):
        raise ValueError("Incomplete quiz")
    solved = [k for k, v in correct.items() if all(v)]
    return {
        "pairs": len(solved),
        "solved": solved,
        "correct": sum(slices),
        "agree": slices[0],
        "differ": slices[1],
        "invalid": invalid,
    }


def prepare(root, source):
    report = json.loads((root / "report.json").read_text())[source]
    texts = {r["id"]: r["messages"][0]["content"].split("Now answer this request. ")[1] for r in prompts()}
    rows = {r["id"]: r["output"] for r in read(root / (source + ".jsonl"))}

    def one(k):
        sql = {i: rows[k.replace("transfer/0/", f"transfer/{i}/")] for i in "012"}
        cases, votes = signatures(texts[k], sql)
        index = choose(votes)
        original = report["choices"][k]
        if index is not None and [list(v) for v in cases[index]] != original["example"]["attempts"]:
            raise ValueError("Changed probe")
        if winner(votes, sql) != original["vote"]:
            raise ValueError("Changed vote")
        return sql, votes, index

    keys = list(report["choices"])
    with ThreadPoolExecutor(max_workers=4) as pool:
        probes = dict(zip(keys, pool.map(one, keys), strict=True))
    return report, probes


def downstream(outputs, source, prepared):
    report, probes = prepared
    picks = {}
    exact = asked = invalid = 0
    for k, (sql, votes, index) in probes.items():
        picks[k] = None
        if index is None:
            continue
        value = number(outputs[source + "/" + k])
        asked += 1
        invalid += value is None
        if value is None:
            continue
        exact += value == report["choices"][k]["example"]["reply"]
        picks[k] = winner(retain(votes, index, value), sql)
    good = {k: {i for i, v in outcomes.items() if v["passed"]} for k, outcomes in report["outcomes"].items()}
    return {
        "asked": asked,
        "exact": exact,
        "invalid": invalid,
        "all": totals(picks, good),
        "primary": totals({k: v for k, v in picks.items() if int(k.split("/")[3]) >= 4}, good),
        "selected": picks,
    }


def run(folder):
    transfer = folder.parents[1] / "transfer/results"
    expected = data.prompts(transfer)
    prepared = {s: prepare(transfer, s) for s in data.SOURCES}
    models = {}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "lessons"
        data.write_training(root)
        for seed in ("41", "42", "43"):
            p = folder / seed
            if read(p / "questions.jsonl") != expected:
                raise ValueError("Changed verifier inputs")
            stats = json.loads((p / "training.json").read_text())
            for arm in data.ARMS:
                path = next((root / arm).glob("*.jsonl"))
                if hashlib.sha256(path.read_bytes()).hexdigest() != stats[arm]["sha256"]:
                    raise ValueError("Changed lessons")
            for label in (["base"] if seed == "41" else []) + list(data.ARMS):
                rows = read(p / (label + ".jsonl"))
                if [r["id"] for r in rows] != [r["id"] for r in expected] + list(answers()):
                    raise ValueError(label)
                outputs = {r["id"]: r["output"] for r in rows}
                models[label if label == "base" else label + "-" + seed] = {
                    "quiz": quiz(outputs),
                    "arc": science_score(answers(), {k: outputs[k] for k in answers()}),
                    "downstream": {s: downstream(outputs, s, prepared[s]) for s in data.SOURCES},
                }
    return {
        "controls": {s: {k: prepared[s][0][k] for k in ("all", "primary")} for s in data.SOURCES},
        "models": models,
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1])), indent=2, allow_nan=False) + "\n")
