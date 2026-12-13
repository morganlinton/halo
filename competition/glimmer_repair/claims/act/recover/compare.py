"""Apply the advance decision rule and compare the same cases across seeds and feedback conditions."""

import json
import sys

from .verify import ROOT, SEEDS, read


def transitions(a, b, metric):
    if set(a) != set(b):
        raise ValueError("Unmatched requests")
    result = {"gained": [], "lost": [], "both": [], "neither": []}
    for key in sorted(a):
        label = (("neither", "gained"), ("lost", "both"))[int(a[key][metric])][int(b[key][metric])]
        result[label].append(key)
    return result


def compare(root):
    by_seed = {}
    wins = ordinary_false = recovery_false = 0
    for seed in SEEDS:
        names = [f"ordinary-{seed}", f"recovery-{seed}"]
        a, b = [read(root / (n + ".json")) for n in names]

        def counts(report):
            return (
                report["slices"]["needs_wrapper"]["recovered"],
                report["slices"]["all"]["verified"],
                report["slices"]["all"]["false_done"],
            )

        ar, av, af = counts(a)
        br, bv, bf = counts(b)
        won = br > ar and bv > av
        wins += int(won)
        ordinary_false += af
        recovery_false += bf
        row = {
            "improved_both": won,
            "verified_changes": transitions(a["records"], b["records"], "verified"),
            "false_done_changes": transitions(a["records"], b["records"], "false_done"),
        }
        blind = root / (names[1] + "-blind.json")
        if blind.exists():
            control = read(blind)
            row["visible_vs_blind"] = transitions(control["records"], b["records"], "verified")

            def actions(name):
                result = {}
                for line in (root / (name + ".jsonl")).read_text().splitlines():
                    item = json.loads(line)
                    result.setdefault(item["id"], []).append(item["action"])
                return result

            x, y = actions(names[1]), actions(names[1] + "-blind")
            row["identical_action_sequences"] = [k for k in x if x[k] == y[k]]
        by_seed[str(seed)] = row
    return {
        "promising": wins >= 2 and recovery_false <= ordinary_false,
        "wins": wins,
        "ordinary_false": ordinary_false,
        "recovery_false": recovery_false,
        "seeds": by_seed,
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(compare(ROOT), indent=2, sort_keys=True) + "\n")
