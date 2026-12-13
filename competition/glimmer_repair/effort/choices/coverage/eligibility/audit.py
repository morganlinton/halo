"""Replay scores, validate training records and apply the rule fixed before inference."""

import json
import sys
import tempfile
from pathlib import Path

from ..verify import require, sql_check
from .build import TEST, cases, prepare
from .score import report

ARMS = ("ordinary", "matched", "shuffled")


def rows_for(runs, arm):
    return [runs[f"{arm}-{seed}"] for seed in (41, 42, 43)]


def counts(runs, arm):
    return [r["pairs"]["exact_sources"]["count"] for r in rows_for(runs, arm)]


def errors(runs, arm):
    return sum(r["questions"]["false_complete"] for r in rows_for(runs, arm))


def qualifies(runs):
    m = counts(runs, "matched")
    if sum(m) <= 3 * runs["base"]["pairs"]["exact_sources"]["count"]:
        return False
    for control in ("ordinary", "shuffled"):
        c = counts(runs, control)
        if (
            sum(m) <= sum(c)
            or sum(x > y for x, y in zip(m, c, strict=True)) < 2
            or errors(runs, "matched") > errors(runs, control)
        ):
            return False
    return True


def shared(runs, arm, metric):
    return set.intersection(*(set(r["pairs"][metric]["passed"]) for r in rows_for(runs, arm)))


def ranking(path):
    margins = {r["id"]: r["yes"] - r["no"] for r in map(json.loads, path.read_text().splitlines())}
    rows = list(cases())
    wins = ties = 0
    for i in range(0, len(rows), 4):
        for view in (0, 1):
            a, b = rows[i + view], rows[i + view + 2]
            for k in a["feeds"]:
                if a["feeds"][k]["valid"] == b["feeds"][k]["valid"]:
                    continue
                good, bad = (a, b) if a["feeds"][k]["valid"] else (b, a)
                delta = margins[good["id"] + "/" + k] - margins[bad["id"] + "/" + k]
                wins += delta > 0
                ties += delta == 0
    return [wins, ties]


def detail(path):
    votes = {r["id"]: r["yes"] > r["no"] for r in map(json.loads, path.read_text().splitlines())}
    rows = list(cases())
    extra = missed = changed = stable = 0
    for i in range(0, len(rows), 4):
        for view in (0, 1):
            a, b = rows[i + view], rows[i + view + 2]
            for k in a["feeds"]:
                gold = [r["feeds"][k]["valid"] for r in (a, b)]
                pred = [votes[r["id"] + "/" + k] for r in (a, b)]
                extra += sum(v and not g for v, g in zip(pred, gold, strict=True))
                missed += sum(g and not v for v, g in zip(pred, gold, strict=True))
                if pred == gold:
                    if gold[0] != gold[1]:
                        changed += 1
                    else:
                        stable += 1
    return [512 - extra - missed, extra, missed, changed, stable]


def tables(root):
    here = Path(__file__).parent
    with tempfile.TemporaryDirectory() as tmp:
        require(prepare(Path(tmp) / "inputs") == json.loads((here / "frozen.json").read_text()), "input digest")
    sql_check(list(cases()))
    runs = report(root)
    lines = [
        "# Which fields count?",
        "",
        "The matched method "
        + ("passed" if qualifies(runs) else "did not pass")
        + " the [advance rule](../README.md) fixed at 9411bbc5.",
        "",
        "Each pair has two goals and two presentations. Exact requires every field choice to be right throughout. Decision only checks whether all assigned IDs have a verdict. False complete counts individual incomplete reports called complete. False missing counts the reverse. Each error column has 64 opportunities per run.",
        "",
        "| Run | Exact /32 | Decision /32 | False complete | False missing | Training tokens |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    tokens = {}
    for name, v in runs.items():
        size = "—"
        if name not in ("base", "overlap"):
            state = json.loads((root / name / "trainer_state.json").read_text())
            require(state["global_step"] == 8, name)
            require(len(bytes.fromhex((root / name / "adapter.sha256").read_text().split()[0])) == 32, name)
            size = state["log_history"][-1]["num_attended_tokens_seen"]
            tokens[name] = size
        q = v["questions"]
        lines.append(
            f"| {name} | {v['pairs']['exact_sources']['count']} | {v['pairs']['decision']['count']} | {q['false_complete']} | {q['false_missing']} | {size} |"
        )
    require(len({v for k, v in tokens.items() if not k.startswith("ordinary")}) == 1, "conversation budgets differ")
    lines += [
        "",
        "## Same pairs solved in every training run",
        "",
        "| Method | Exact /32 | Decision /32 |",
        "|---|---:|---:|",
    ]
    for a in ARMS:
        lines.append(f"| {a} | {len(shared(runs, a, 'exact_sources'))} | {len(shared(runs, a, 'decision'))} |")
    lines += [
        "",
        "## Exact pairs by workflow",
        "",
        "Each workflow contributes four related pairs. Triples follow seed order 41, 42, 43. Original Glimmer ran once.",
        "",
        "| Workflow | Original | Ordinary | Matched | Shuffled |",
        "|---|---:|---:|---:|---:|",
    ]
    for domain, *_ in TEST:

        def count(r, key=domain):
            return str(r["pairs"]["exact_sources"]["by_kind"].get(key, 0))

        values = [count(runs["base"])] + [", ".join(map(count, rows_for(runs, a))) for a in ARMS]
        lines.append("| " + " | ".join([domain, *values]) + " |")
    lines += [
        "",
        "## Individual choices",
        "",
        "After the first seed scored zero exact pairs, we added this diagnostic. Each field appears under two goals. "
        "Switch and Stay count fields judged correctly under both goals, split by whether eligibility should change. "
        "Each presentation counts separately. Extra means accepting an irrelevant field. Missed means rejecting a relevant field.",
        "",
        "| Run | Correct /512 | Extra /288 | Missed /224 | Switch /160 | Stay /96 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name in runs:
        if name != "overlap":
            values = detail(root / f"{name}.jsonl")
            lines.append("| " + name + " | " + " | ".join(map(str, values)) + " |")
    lines += [
        "",
        "## Does the score move in the right direction?",
        "",
        "We added this diagnostic after seeing opposing response biases in the first two seeds. For each field that changes eligibility, compare its Y minus N score under the two goals. Count a win when the eligible goal gets the higher score. A model can rank the goals correctly while answering yes to both. We keep the original decision threshold throughout.",
        "",
        "| Run | Higher when eligible /160 | Ties /160 |",
        "|---|---:|---:|",
    ]
    for name in runs:
        if name != "overlap":
            wins, ties = ranking(root / f"{name}.jsonl")
            lines.append(f"| {name} | {wins} | {ties} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.stdout.write(tables(Path(sys.argv[1])))
