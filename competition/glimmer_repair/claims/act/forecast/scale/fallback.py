"""Exploratory review only when the first external prediction was missing."""

import json
import sys

from .external_retry import direct
from .independent import load, prompts, validate
from .retry_review import agrees
from .review import plans
from .world import ROOT, sessions


def summarize():
    root = ROOT / "independent_results"
    initial = load(root, large=True)
    missing = {k: v for k, v in prompts(True).items() if not initial[k]}
    extra = validate(json.loads((root / "second.json").read_text()), missing)
    keys = list(sessions("final"))
    first = {k: k.rsplit("/", 1)[0] + "/00" for k in keys}
    base = {k: initial[first[k]] for k in keys}
    result = {"withhold": direct(base), "accept": direct({k: base[k] or extra[first[k]] for k in keys})}
    paths = {"guided": ROOT / "results/base/guidedfinal.jsonl.gz"}
    for arm in ("plain1", "plan1", "compare1"):
        for seed in (503, 547, 593):
            name = f"{arm}-{seed}"
            paths[name] = ROOT / "results" / name / "final.jsonl.gz"
    for name, path in paths.items():
        votes = plans(path)
        if set(votes) != set(keys):
            raise ValueError("Missing reviewer trace")
        predictions = base.copy()
        for key in keys:
            if not base[key] and agrees(votes[key], extra[first[key]]):
                predictions[key] = extra[first[key]]
        result[name] = direct(predictions)
    return result


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(), sort_keys=True, indent=2) + "\n")
