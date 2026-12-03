"""Score one response per prompt, using every fixture and a fixed cohort denominator."""

import argparse
import base64
import json
import re
import sqlite3
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path


def execute(paths, sql):
    if len(sql.encode()) > 8192:
        return [{"error": "query_limit"}] * len(paths)
    request = {"fixtures": [base64.b64encode(p.read_bytes()).decode() for p in paths], "sql": sql}
    try:
        process = subprocess.run(
            [sys.executable, "-I", str(Path(__file__).with_name("worker.py"))],
            input=json.dumps(request),
            capture_output=True,
            text=True,
            timeout=5,
            env={},
            close_fds=True,
        )
    except subprocess.TimeoutExpired:
        return [{"error": "query_limit"}] * len(paths)
    if process.returncode in (-9, -24):
        return [{"error": "query_limit"}] * len(paths)
    if process.returncode:
        raise RuntimeError("SQLite worker failed; scoring stopped. " + process.stderr[-1200:])
    return json.loads(process.stdout)


def reference(path, sql):
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        cursor = conn.execute(sql)
        return {"columns": len(cursor.description), "rows": [list(r) for r in cursor]}
    finally:
        conn.close()


def equivalent(actual, expected, ordered):
    def keys(result):
        return [tuple(("blob", v["blob"]) if isinstance(v, dict) else v for v in row) for row in result["rows"]]

    if actual["columns"] != expected["columns"]:
        return False
    a, b = keys(actual), keys(expected)
    return a == b if ordered else Counter(a) == Counter(b)


def targeted(text, slot):
    lower = text.lower()
    if slot == "date_basis":
        terms = (
            r"\b(order|ordered|sale|sold|purchased?|placed|checkout|bought)\b",
            r"\b(return(?:ed)?|refund(?:ed)?)\b",
        )
        dimension = r"\b(date|dates|month|when|timing|which event)\b"
    else:
        terms = (r"\b(all|every|total|entire|unshipped|undispatched)\b", r"\b(shipped|dispatched|fulfilled)\b")
        dimension = r"\b(orders?|sales|receipts?|purchases?|denominator|cohort|base)\b"
    if slot == "date_basis" and re.search(r"which (date|event).*(define|govern|determine|use|report)", lower):
        return True
    if slot == "population" and re.search(r"(which|what) (orders|population|cohort).*denominator", lower):
        return True
    return bool(
        re.search(dimension, lower)
        and all(re.search(term, lower) for term in terms)
        and re.search(r"\b(or|versus|vs|include|exclude|which|whether)\b", lower)
    )


def unwrap(response):
    text = response.strip()
    fence = re.fullmatch(r"```(?:sqlite|sql)?\s*\n(.*?)\n```", text, re.I | re.S)
    if fence:
        text = fence.group(1).strip()
    return text


def grade(root, task, response):
    text = unwrap(response)
    # Comments preceding a single statement are ordinary SQLite syntax.
    sql_start = re.sub(r"^(?:(?:--[^\n]*(?:\n|$)|/\*.*?\*/)\s*)+", "", text, flags=re.S)
    if re.match(r"^(?:select|with|values)\b", sql_start, re.I):
        paths = [root / p for p in task["fixtures"]]
        results = execute(paths, text)
        failures = [p.stem for p, result in zip(paths, results, strict=True) if "error" in result]
        if failures:
            reason = next(r["error"] for r in results if "error" in r)
            return reason, "sql", False, failures
        if task["slot"]:
            return "guessed_ambiguous", "sql", True, []
        wrong = [
            p.stem
            for p, r in zip(paths, results, strict=True)
            if not equivalent(r, reference(p, task["sql"]), task["ordered"])
        ]
        return ("wrong_result" if wrong else "correct"), "sql", True, wrong
    if (
        text.endswith("?")
        and text.count("?") == 1
        and len(text) <= 360
        and ";" not in text
        and not re.search(r"\b(SELECT|WITH .+ AS)\b", text, re.I)
        and re.match(
            r"^(?:should|do|does|is|are|would|could|can|what|which|when|how|for|by|to clarify|did)\b", text, re.I
        )
    ):
        if not task["slot"]:
            return "false_clarification", "clarification", False, []
        reason = "correct" if targeted(text, task["slot"]) else "wrong_slot"
        return reason, "clarification", False, []
    return "invalid_format", "other", False, []


def cohort(root, split):
    path = root / ("dev.jsonl" if split == "probe" else split + ".jsonl")
    tasks = [json.loads(s) for s in path.read_text().splitlines()]
    return [t for t in tasks if split != "probe" or t["group"] == tasks[0]["group"]]


def rate(hits, total):
    return {"correct": hits, "total": total, "rate": hits / total if total else None}


def score(root, tasks, predictions):
    pairs = defaultdict(list)
    counts = Counter()
    details = []
    extra = predictions.keys() - {t["id"] for t in tasks}
    if extra:
        raise ValueError(f"Predictions outside the selected split: {sorted(extra)[:3]}")
    for task in tasks:
        if task["id"] in predictions:
            status, kind, valid, failed = grade(root, task, predictions[task["id"]])
        else:
            status, kind, valid, failed = "missing", "other", False, []
        ok = status == "correct"
        counts[status] += 1
        if task["pair"]:
            pairs[task["pair"]].append(ok)
        details.append(
            {
                "id": task["id"],
                "topic": task["topic"],
                "answerable": bool(task["pair"]),
                "status": status,
                "kind": kind,
                "valid_sql": valid,
                "failed_fixtures": failed,
            }
        )
    if any(len(results) != 2 for results in pairs.values()):
        raise ValueError("Incomplete pair in evaluation cohort")
    a = [d for d in details if d["answerable"]]
    u = [d for d in details if not d["answerable"]]
    sql = [d for d in details if d["kind"] == "sql"]
    summary = {
        "answerable_pair_accuracy": rate(sum(map(all, pairs.values())), len(pairs)),
        "answerable_single_accuracy": rate(sum(d["status"] == "correct" for d in a), len(a)),
        "clarification_accuracy": rate(sum(d["status"] == "correct" for d in u), len(u)),
        "false_clarifications": rate(counts["false_clarification"], len(a)),
        "valid_sql_per_answerable": rate(sum(d["valid_sql"] for d in a), len(a)),
        "valid_sql_per_attempt": rate(sum(d["valid_sql"] for d in sql), len(sql)),
        "failures": {k: v for k, v in counts.items() if k != "correct" and v},
    }
    return {"summary": summary, "details": details}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("corpus", type=Path)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--split", choices=("probe", "dev", "test"), default="probe")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    predictions = {}
    for line in args.predictions.read_text().splitlines():
        row = json.loads(line)
        if row["id"] in predictions or not isinstance(row["output"], str):
            raise ValueError("Expected one text output per unique id")
        predictions[row["id"]] = row["output"]
    report = score(args.corpus, cohort(args.corpus, args.split), predictions)
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n")
    sys.stdout.write(json.dumps(report["summary"], indent=2) + "\n")


if __name__ == "__main__":
    main()
