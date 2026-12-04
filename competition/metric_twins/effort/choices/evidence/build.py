"""Freeze training inventories, individual probes and a separate hosted-model comparison."""

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

from ..build import SYSTEM, encode
from .cases import ALTERNATE, CASES, HISTORY

RULES = """Choose the appropriate analysis. Reply with one letter only.
D = describe observed rates among records with a known outcome.
E = estimate the effect of assigning each policy using original arm rates.
S = assignment depends on unmeasured prognostic factors. Seek an independent assignment design.
M = assignment was independent but informative missing outcomes prevent the requested point estimate. Recover outcomes.
For a historical description use D even if assignment or coverage is imperfect. For a rollout use E only when justified. Target the study population under original assignment, including normal overrides. Assume consistency, no interference, both arms represented and no other problems. No unmentioned data or identifying assumptions are available.
Examples: self-selected tool, report recorded rates -> D. Fair coin, complete outcomes, rollout -> E. Hidden risk drives allocation, rollout -> S. Fair coin, lost outcomes tied to failure, rollout -> M."""
PAIRS = ["DE", "DS", "DM", "ES", "EM", "SM"]


def turns(text):
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": RULES + "\n" + text}]


def practice():
    r = random.Random(726)
    pairs = []
    for i in range(72):
        a, b = PAIRS[i % 6]
        state = b if a == "D" else None
        domain = [
            "patches",
            "tickets",
            "test fixes",
            "refactors",
            "pull requests",
            "build repairs",
            "API changes",
            "editor fixes",
        ][i // 9]
        prefix = f"Project {i + 1} compared two coding models on {domain}. "
        good = r.choice(
            [
                "A random number assigned the model.",
                "An independent coin selected the model.",
                "The scheduler drew model names from a hat.",
            ]
        )
        bad = r.choice(
            [
                "Developers chose models based on unlogged difficulty.",
                "Private risk judgments determined routing.",
                "The lead used hidden complexity to select a model.",
            ]
        )
        full = r.choice(["Every outcome is known.", "No result is missing.", "We recovered every verdict."])
        lost = r.choice(
            [
                "Some outcomes vanished depending on success.",
                "Failures may go unreported and their outcomes are unknown.",
                "Difficult cases lost verdicts with no recovery.",
            ]
        )
        history = r.choice(["Summarize recorded success by group.", "Describe only the cases with known verdicts."])
        policy = r.choice(
            [
                "Estimate what assigning each model would achieve.",
                "Predict the success rate under each routing policy for everyone.",
            ]
        )

        pair = []
        for label in (a, b):
            condition = state or label
            text = prefix + " ".join(
                [
                    bad if condition == "S" else good,
                    lost if condition == "M" else full,
                    history if label == "D" else policy,
                ]
            )
            pair.append(turns(text)[1:] + [{"role": "assistant", "content": label}])

        if (i // 6) % 2:
            pair.reverse()
        pairs.append(pair)
    r.shuffle(pairs)
    return pairs


def evaluation():
    data = []
    for name, context, left, right, q1, q2, a, b in CASES:
        for side, (fact, qs, label) in enumerate([(left, q1, a), (right, q2, b)]):
            for wording, q in enumerate((qs[0], ALTERNATE[name][int(qs != HISTORY)])):
                assert q
                text = " ".join([context, fact, q])
                data.append({"id": f"{name}/{side}/{wording}", "text": text, "answer": label})
    return data


def batches(data):
    r = random.Random(829)
    groups = [[] for _ in range(4)]
    for i in range(0, len(data), 4):
        block = data[i : i + 4]
        r.shuffle(block)
        for group, row in zip(groups, block, strict=True):
            group.append(row)
    for group in groups:
        r.shuffle(group)
    return groups


def batch_text(group):
    return (
        RULES
        + "\nApply the rule independently to each numbered case. Return one numbered letter per line, in order.\n"
        + "\n".join(f"{i}. {x['text']}" for i, x in enumerate(group, 1))
    )


def build(root):
    root.mkdir(parents=True, exist_ok=False)
    pairs = practice()
    system = [{"role": "system", "content": SYSTEM}]
    for arm in ("ordinary", "paired", "shuffled"):
        rows = []
        for i, (x, y) in enumerate(pairs):
            if arm == "shuffled":
                y = pairs[(i + 1) % len(pairs)][1]
            for chunk in [x, y] if arm == "ordinary" else [x + y]:
                rows.append({"messages": system + chunk})
        (root / (arm + ".jsonl")).write_bytes(encode(rows))
    data = evaluation()
    (root / "probe.jsonl").write_bytes(encode({"id": x["id"], "messages": turns(x["text"])} for x in data))
    for i, group in enumerate(batches(data), 1):
        (root / f"spark-{i}.txt").write_text(batch_text(group))
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.iterdir())}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    sys.stdout.write(json.dumps(build(p.parse_args().root), indent=2) + "\n")
