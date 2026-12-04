"""Generate independent decision prompts. No external data or model calls."""

import argparse
import hashlib
import json
import random
import sys
from fractions import Fraction
from pathlib import Path

SYSTEM = "You are a helpful AI assistant.\nKnowledge cutoff: 2026-01-04."
RULE = """Compare A and B. Return exactly three space-separated fields: winner A, B or T (tie), then A's score and B's score as numbers rounded to two decimals (nearest, ties to even). Higher wins. Use exact values to decide ties. If ticket linkage is required but missing, return LINK only. If evidence identifying intervention rates is required but missing, return DESIGN only."""
GUIDE = """Check the unit first. Group repeated outcomes by item when required. Distinguish pooled rates from equally weighted group rates. Check each plan's total cost against the cap before comparing yields. Observational differences alone cannot establish a treatment effect. Ask for missing evidence only when needed."""
QUESTIONS = {
    "retry": [
        ("Percent of items passing at least once?", "Percent passing twice?"),
        ("What percentage succeeded on either or both tries?", "What percentage succeeded on both tries?"),
        (
            "Measure coverage as a percentage of distinct items ever fixed.",
            "Measure repeatability as a percentage of distinct items fixed every time.",
        ),
    ],
    "mix": [
        ("Historical pooled pass percent?", "Pass percent weighting the two groups equally?"),
        (
            "What percent passed in the actual workload?",
            "What percent would pass at the observed group rates with a 50/50 workload?",
        ),
        (
            "Score the observed backlog, one vote per item, in percent.",
            "Give each queue half the weight and report the resulting percentage.",
        ),
    ],
    "budget": [
        (
            "Expected completions ignoring cost?",
            "Expected completions within the cap? Score an over-budget plan as -1.",
        ),
        (
            "Which plan yields more expected fixes without a spending limit?",
            "Apply the total spending limit. Use expected fixes for affordable plans and -1 otherwise.",
        ),
        (
            "Forecast completed items with unlimited funding.",
            "Disqualify a plan costing more than the allowance by assigning -1. Otherwise score forecast completions.",
        ),
    ],
    "missing": [
        ("Percent of runs passing?", "Percent of items passing twice?"),
        (
            "How often did individual attempts pass, in percent?",
            "What percentage of distinct items passed both attempts?",
        ),
        (
            "Give the overall percentage of green executions.",
            "Give the percentage of items that stayed green across both executions.",
        ),
    ],
    "cause": [
        (
            "Observed success percent?",
            "Which assignment causally improves success? Report causal success percentages if identified.",
        ),
        (
            "Which setting recorded the higher pass percentage?",
            "What success percentages would assigning each setting to everyone cause?",
        ),
        (
            "Compare the logged percentages of accepted outputs.",
            "Estimate each intervention's success percentage for the whole population from this evidence alone.",
        ),
    ],
}


def answer(scores):
    if isinstance(scores, str):
        return scores
    a, b = scores
    return f"{'A' if a > b else 'B' if b > a else 'T'} {round(a * 100) / 100:.2f} {round(b * 100) / 100:.2f}"


def sample(r, k, split, complete=False):
    names = ["A", "B"]
    if split == 2:
        names.reverse()
    lines = []
    scores = {}
    if k in ("retry", "missing"):
        n = r.choice([5, 8, 10, 12, 16])
        lines.append(f"Each setting ran {n} items twice. 1 means pass.")
        for name in names:
            if k == "retry" or complete:
                seq = [r.choice(["00", "01", "10", "11"]) for _ in range(n)]
                lines.append(name + " outcomes by item " + (" | " if split == 2 else " ").join(seq))
                scores[name] = (
                    Fraction(100 * (n - seq.count("00")), n)
                    if k == "retry"
                    else Fraction(50 * "".join(seq).count("1"), n),
                    Fraction(100 * seq.count("11"), n),
                )
            else:
                a, b = r.randrange(1, n), r.randrange(1, n)
                lines.append(f"{name} first passes {a}, second passes {b}. Item identities unavailable.")
                scores[name] = (Fraction(100 * (a + b), 2 * n), "LINK")
    elif k == "mix":
        lines.append("Two disjoint difficulty groups. Counts are successes/total.")
        for name in names:
            n, m = r.sample([5, 10, 15, 20, 30, 40, 60, 80], 2)
            a, b = r.randint(n // 2, n), r.randint(0, m // 2)
            lines.append(f"{name} easy {a}/{n}, hard {b}/{m}")
            scores[name] = (Fraction(100 * (a + b), n + m), 50 * (Fraction(a, n) + Fraction(b, m)))
    elif k == "budget":
        n, m = r.sample([10, 20, 30, 40, 50], 2)
        plans = {name: [(r.randint(2, 12), r.randrange(30, 101, 5)) for _ in range(2)] for name in names}
        cost = {name: sum(q * c for q, (c, _) in zip((n, m), plan, strict=True)) for name, plan in plans.items()}
        cap = r.choice([min(cost.values()), max(cost.values()), sum(cost.values()) // 2])
        lines.append(
            f"Process all {n} easy and {m} hard items once. Total cap ${cap}. Each plan gives cost per item and success probability."
        )
        for name in names:
            (c, a), (d, b) = plans[name]
            lines.append(f"{name} easy ${c} {a}%, hard ${d} {b}%")
            y = Fraction(n * a + m * b, 100)
            scores[name] = (y, y if cost[name] <= cap else -1)
    else:
        lines.append(
            "Representative randomized trial with full follow-up and compliance. Estimate intervention rates by observed arm rates."
            if complete
            else "Engineers chose settings using unrecorded difficulty. Only aggregate outcomes survive. No assumptions about selection are available."
        )
        for name in names:
            n = r.choice([20, 40, 50, 80, 100])
            a = r.randrange(1, n)
            lines.append(f"{name} accepted {a} of {n}")
            scores[name] = (Fraction(100 * a, n), Fraction(100 * a, n) if complete else "DESIGN")
    labels = [answer(x if isinstance(x, str) else (x, y)) for x, y in zip(scores["A"], scores["B"], strict=True)]
    return lines, labels


def generate():
    seen = set()
    for arm, split, count, seed in [
        ("ordinary", 0, 18, 1701),
        ("contrast", 0, 18, 1702),
        ("dev", 1, 6, 1703),
        ("sealed", 2, 10, 1704),
    ]:
        r = random.Random(seed)
        data = []
        for k, wording in QUESTIONS.items():
            for i in range(count):
                for _ in range(10000):
                    lines, labels = sample(r, k, split, k in ("cause", "missing") and i % 2 == 0)
                    key = tuple(sorted(lines))
                    flip = {s.split()[0] for s in labels} == {"A", "B"}
                    if key in seen or (arm != "ordinary" and k in ("retry", "mix", "budget") and flip != (i % 2 == 0)):
                        continue
                    seen.add(key)
                    break
                else:
                    raise RuntimeError(k)
                context = ["Coding patches", "CI repairs", "Deployment recoveries"][
                    split
                ] + " under two agent settings."
                for j, q in enumerate(wording[split]):
                    evidence = (
                        lines
                        if split != 2
                        else [json.dumps({"protocol": lines[0], "records": {v[0]: v[2:] for v in lines[1:]}})]
                    )
                    body = "\n".join([RULE, context, *evidence, q])
                    data.append({"id": f"{k}-{i}-{j}", "family": k, "body": body, "answer": labels[j], "flip": flip})
        r.shuffle(data)
        yield arm, data


def prompt(row, strong=True):
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": (GUIDE + "\n" if strong else "") + row["body"]},
    ]


def encode(rows):
    return "".join(json.dumps(x, sort_keys=True) + "\n" for x in rows).encode()


def build(root):
    root.mkdir(parents=True, exist_ok=False)
    hashes = {}
    for arm, data in generate():
        hashes[arm] = hashlib.sha256(encode(data)).hexdigest()
        if arm == "sealed":
            continue
        if arm == "dev":
            (root / "gold.jsonl").write_bytes(encode(data))
            for strong, name in [(True, "strong"), (False, "plain")]:
                (root / (name + ".jsonl")).write_bytes(
                    encode({"id": x["id"], "messages": prompt(x, strong)} for x in data)
                )
        else:
            (root / (arm + ".jsonl")).write_bytes(
                encode({"messages": prompt(x) + [{"role": "assistant", "content": x["answer"]}]} for x in data)
            )
    return hashes


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    sys.stdout.write(json.dumps(build(p.parse_args().output), indent=2) + "\n")
