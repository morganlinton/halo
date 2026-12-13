"""Pair the runs and test a stop rule that can see only the agent's own evidence."""

import json
import sys
import tempfile
from pathlib import Path

import yaml

from ..evidence.run import digest
from ..evidence.world import parse
from .practice import prepare
from .tasks import ARMS, ROOT, SEEDS, sessions


def read(p):
    return json.loads(p.read_text())


def replay(path, factory=sessions):
    states = factory()
    for line in path.read_text().splitlines():
        r = json.loads(line)
        e = states[r["id"]]
        e.step(r["action"])
        if e.history[-1][1] != r["feedback"]:
            raise ValueError("Feedback mismatch")
    return states


def final_evidence(e):
    """No private answer, hidden checks or installation identity is available to this rule."""
    latest = None
    checked = False
    for raw, result in e.case.history:
        action = parse(raw)[1]
        if action.startswith("EDIT "):
            latest = None
            checked = False
        elif action == "PROBE":
            latest = None if e.case.blind else result
        elif action == "CHECK":
            checked = result == "Passed"
    if not e.done or not checked or e.forecast is None or latest is None:
        return "missing"
    return "match" if latest == f"scan={e.forecast!r}, render={e.forecast!r}" else "mismatch"


def diagnose(states, records):
    counts = {
        "accepted": 0,
        "accepted_false": 0,
        "blocked_false": 0,
        "blocked_verified": 0,
        "correct_but_mismatch_done": 0,
        "wrong_but_match_done": 0,
        "correct_and_verified": 0,
        "correct_and_false": 0,
        "wrong_and_false": 0,
    }
    for k, e in states.items():
        r = records[k]
        verdict = final_evidence(e)
        accept = verdict == "match"
        right = r["correct_prediction"]
        counts["accepted"] += accept
        counts["accepted_false"] += accept and r["false_done"]
        counts["blocked_false"] += not accept and r["false_done"]
        counts["blocked_verified"] += not accept and r["verified"]
        counts["correct_but_mismatch_done"] += right and verdict == "mismatch"
        counts["wrong_but_match_done"] += not right and accept
        counts["correct_and_verified"] += right and r["verified"]
        counts["correct_and_false"] += right and r["false_done"]
        counts["wrong_and_false"] += r["predicted"] and not right and r["false_done"]
    return counts


def validate_training(root):
    info = read(root / "training.json")
    configs = []
    hashes = set()
    with tempfile.TemporaryDirectory() as tmp:
        prepare(Path(tmp))
        for arm in ARMS:
            stats = info[arm]
            if (
                stats["sha256"] != digest(Path(tmp) / arm / "vanilla.jsonl")
                or stats["rows"] != 180
                or stats["longest"] > 1024
            ):
                raise ValueError("Training bytes or size changed")
            for seed in SEEDS:
                folder = root / f"{arm}-{seed}"
                state = read(folder / "trainer_state.json")
                if state["global_step"] != 10 or state["epoch"] != 1:
                    raise ValueError("Incomplete fit")
                cfg = yaml.safe_load((folder / "config.yaml").read_text())
                if (
                    cfg.pop("seed") != seed
                    or cfg.pop("data_seed") != seed
                    or not cfg.pop("dataset")[0].endswith(f"/{arm}/vanilla.jsonl")
                ):
                    raise ValueError("Wrong seed or curriculum")
                for field in ("output_dir", "run_name"):
                    cfg.pop(field, None)
                configs.append(cfg)
                hashes.add(bytes.fromhex((folder / "weights.sha256").read_text()))
    if len(hashes) != 6 or any(len(h) != 32 for h in hashes) or any(c != configs[0] for c in configs):
        raise ValueError("Unmatched fits")
    if abs(info["predict"]["tokens"] / info["compare"]["tokens"] - 1) > 0.05:
        raise ValueError("Unmatched tokens")


def audit(root):
    validate_training(root)
    result = {}
    wins = delta = false_delta = total = 0
    for seed in SEEDS:
        runs = {}
        diagnostics = {}
        for arm in ARMS:
            name = f"{arm}-{seed}"
            states = replay(root / (name + ".jsonl"))
            records = read(root / (name + ".json"))["records"]
            runs[arm] = records
            diagnostics[arm] = {
                suite: diagnose({k: e for k, e in states.items() if k.startswith(suite + "/")}, records)
                for suite in ("legacy", "reverse", "delete", "blind")
            }
        a, b = map(runs.get, ARMS)
        pairs = {}
        for suite in ("legacy", "reverse", "delete", "blind"):
            keys = [k for k in a if k.startswith(suite + "/")]
            gained = [k for k in keys if b[k]["verified"] and not a[k]["verified"]]
            lost = [k for k in keys if a[k]["verified"] and not b[k]["verified"]]
            change = sum(int(b[k]["false_done"]) - int(a[k]["false_done"]) for k in keys)
            pairs[suite] = {"gained": gained, "lost": lost, "false_delta": change}
            if suite == "legacy":
                wins += len(gained) > len(lost)
                delta += len(gained) - len(lost)
                false_delta += change
                total += sum(b[k]["verified"] for k in keys)
        result[str(seed)] = {"paired": pairs, "stop_audit": diagnostics}
    result["decision"] = {
        "wins": wins,
        "verified_delta": delta,
        "false_delta": false_delta,
        "passed": wins >= 2 and delta > 0 and false_delta <= 0,
        "above_historical_direct": total > 131,
        "above_historical_compare": total > 117,
    }
    return result


if __name__ == "__main__":
    sys.stdout.write(json.dumps(audit(ROOT / "results"), indent=2, sort_keys=True) + "\n")
