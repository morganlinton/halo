"""Replay the selected writer and compare a script that never sees its edits."""

import json
import sys
from collections import Counter

from .independent import load, prompts, validate
from .retry_review import evaluate, scripted
from .review import plans
from .world import ROOT, sessions


def direct(predictions):
    counts = Counter(attempts=len(predictions), wrong=0, verified=0, withheld_or_timeout=0)
    pairs = Counter()
    for key, original in sessions("final").items():
        prediction = predictions[key]
        result = scripted(original, prediction)
        if result is None:
            counts["withheld_or_timeout"] += 1
            continue
        counts["verified"] += int(result["verified"])
        counts["wrong"] += int(result["false_done"])
        pairs[key.split("/")[0]] += int(result["verified"])
    counts["whole_pair"] = sum(n == 8 for n in pairs.values())
    return counts


def summarize(extended=False):
    root = ROOT / "independent_results"
    external = load(root, large=True)
    if extended:
        rows = json.loads((root / "second.json").read_text())
        missing = {k: v for k, v in prompts(True).items() if not external[k]}
        external.update(validate(rows, missing))
    predictions = {k: external[k.rsplit("/", 1)[0] + "/00"] for k in sessions("final")}
    voters = [plans(ROOT / f"results/plan1-{s}/final.jsonl.gz") for s in (547, 593)]
    if any(v.keys() != predictions.keys() for v in voters):
        raise ValueError("Missing agreement votes")
    results = evaluate(ROOT / "results/plan1-503/final.jsonl.gz", "final", predictions, voters)
    results["direct"] = direct(predictions)
    return results


if __name__ == "__main__":
    for name, extended in (("first", False), ("extended", True)):
        sys.stdout.write(name + "\n" + json.dumps(summarize(extended), indent=2, sort_keys=True) + "\n")
