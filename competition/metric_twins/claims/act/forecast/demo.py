"""Replay a real failed stop and a scripted repair starting from the same model prediction."""

import sys

from . import adapt, offset
from .audit import replay
from .certify import inspect_case
from .tasks import ROOT


def example():
    key = "tripled/00-00"
    original = replay(ROOT / "offset_results/program-137.jsonl", lambda: offset.sessions(True))[key]
    repair = offset.sessions(True)[key]
    list(adapt.decisions(repair, original.history[0][0]))
    if inspect_case(original.case)["status"] != "different" or inspect_case(repair.case)["status"] != "equivalent":
        raise ValueError("Example no longer matches the archive")
    return original, repair


if __name__ == "__main__":
    for title, episode in zip(
        ("Recorded Glimmer", "Scripted repair using Glimmer's first action"), example(), strict=True
    ):
        sys.stdout.write(f"\n{title}\n{episode.case.ticket.text}\n")
        for action, result in episode.history:
            sys.stdout.write(f"  {action} -> {result}\n")
        sys.stdout.write(f"Independent verdict = {inspect_case(episode.case)['status']}\n")
