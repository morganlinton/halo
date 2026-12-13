"""Compare only the precision retained by the replay logger."""

import json
import sys

from .world import ROOT

FIELDS = (
    "loss",
    "grad_norm",
    "learning_rate",
    "mean_token_accuracy",
    "num_attended_tokens_seen",
    "num_unmasked_output_tokens_seen",
)


def compare(original, replay):
    if not replay or len(replay) > len(original):
        raise ValueError("Invalid prefix length")
    first = dict.fromkeys(FIELDS)
    mismatches = {field: [] for field in FIELDS}
    for i, row in enumerate(replay):
        ref = original[i]
        if row["step"] != i + 1 or ref["step"] != i + 1:
            raise ValueError("Misaligned training history")
        different = []
        for field in FIELDS:
            old, new = ref[field], row[field]
            if old != new and float(f"{old:.4g}") != new:
                different.append(field)
                mismatches[field].append(i + 1)
                if first[field] is None:
                    first[field] = {"step": i + 1, "original": old, "replay": new}
        if row["matches"] != (not different):
            raise ValueError("Stored match flag disagrees with log precision")
    return {"steps": len(replay), "first_displayed_difference": first, "different_steps": mismatches}


def summarize():
    original = json.loads((ROOT / "results/plan1-503/trainer_state.json").read_text())
    replay = json.loads((ROOT / "results/fit-prefix.json").read_text())
    return {
        "data_match": replay["data_match"],
        "config_match": replay["config_match"],
        "original_steps": original["global_step"],
        **compare(original["log_history"], replay["steps"]),
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(), indent=2, sort_keys=True) + "\n")
