"""Compare the intersection of solved pairs across training seeds."""

import json
import sys

from .report import HERE


def compare():
    main = json.loads((HERE / "results/report.json").read_text())
    shuffled = json.loads((HERE / "control/report.json").read_text())
    repeat = json.loads((HERE / "repeat/report.json").read_text())
    result = {}
    for mode in ("original", "original-worked", "plain", "worked"):
        group = repeat if mode == "original-worked" else main[mode]
        for arm, models in [("vanilla", group), ("paired", group), ("shuffled", shuffled[mode])]:
            sets = [set(models[f"{arm}-{seed}"]["solved"]) for seed in (41, 42, 43)]
            result.setdefault(mode, {})[arm] = {
                "scores": list(map(len, sets)),
                "always": sorted(set.intersection(*sets)),
                "sometimes": sorted(set.union(*sets) - set.intersection(*sets)),
            }
    return result


if __name__ == "__main__":
    sys.stdout.write(json.dumps(compare(), indent=2) + "\n")
