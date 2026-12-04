"""Build a local case explorer from the archived predictions."""

import argparse
import json
from pathlib import Path

from .audit_cases import records
from .build import evaluation
from .score import action, read
from .transfer import CODES, WORDS, decode

NOTES = {
    "review": "A lottery for dashboard audits says nothing about who received the offer. Randomizing the offer itself supports an estimate of offering the bot, even if some people ignore it.",
    "timeout": "The deadline ledger identifies every outcome in one version. When telemetry loss can hide either outcome, the observed rate can misrepresent the whole group.",
    "rollback": "The records can describe releases with known outcomes. They cannot identify a rollout rate when outcomes disappeared during incidents.",
    "migration": "Equal group sizes do not remove the effect of hidden difficulty on routing. Logged rates remain valid descriptions of these groups.",
    "lint": "The first draw assigned agents. The order of rows has no bearing on the comparison. The question determines whether to describe or estimate.",
    "documentation": "One pilot lost outcomes after assigning assistants fairly. The other recorded outcomes but let writers choose assistants. Fixing those problems requires different evidence.",
    "paging": "Look at what the coin controlled. Randomizing display order leaves private severity judgments in charge of assignment.",
    "compile": "A verified timeout counts as a failure. A failed upload leaves the outcome unknown. Those empty fields look identical in a dashboard.",
    "triage": "Random routing protects assignment. It cannot recover missing outcomes. The remaining records still answer a narrower historical question.",
    "format": "Matching medians on one recorded feature cannot account for unrecorded reasons that influence acceptance.",
    "dependency": "The target is the initial recommendation policy with normal overrides. Keeping updates in their original groups preserves that comparison.",
    "onboarding": "Missing comments are harmless when every task has a verdict. Missing success flags can change the answer even after a lottery.",
}


def render(original, transfer):
    rows = evaluation()
    models = {}
    audit = {}
    extra = records()
    for f in sorted(original.glob("*.jsonl")):
        if f.stem == "spark":
            continue
        raw = read(f)
        new = read(transfer / f.name)
        audit[f.stem] = [[action(new[x["id"]])] for x in extra]
        models[f.stem] = [
            [action(raw[x["id"]]), decode(new["rotated/" + x["id"]], CODES), decode(new["words/" + x["id"]], WORDS)]
            for x in rows
        ]
    payload = json.dumps(
        [[rows, models, NOTES], [extra, audit, {x["id"].split("/")[0]: x["reason"] for x in extra}]]
    ).replace("<", r"\u003c")
    return Path(__file__).with_name("viewer.html").read_text().replace("/*PAYLOAD*/null", payload)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for key in ("original", "transfer", "output"):
        p.add_argument(key, type=Path)
    args = p.parse_args()
    args.output.write_text(render(args.original, args.transfer))
