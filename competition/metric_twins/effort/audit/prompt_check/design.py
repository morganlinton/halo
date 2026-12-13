"""Change only the prompt on two completed comparisons."""

import json
import sys
from pathlib import Path

from ....generate import dump_rows
from ..log_sweep.six.fresh import design as sql
from ..policy_sql.clarify.verifier import data

HERE = Path(__file__).resolve().parent.parent
POLICY = HERE / "policy_sql/clarify"
FRESH = HERE / "log_sweep/six/fresh"
MODES = ("renumber", "plain")


def edit(text, mode):
    if not text.startswith(data.GUIDE + "\n"):
        raise ValueError("Unexpected arithmetic prompt")
    if mode == "renumber":
        guide = data.GUIDE.replace("10", "19").replace("16", "27").replace(" 6", " 8")
    elif mode == "plain":
        guide = data.GUIDE.split(" Example:")[0].replace(
            "one signed integer", "one integer. Use a minus sign only if the calculation gives a negative result"
        )
    else:
        raise ValueError(mode)
    return guide + text[len(data.GUIDE) :]


def requests():
    rows = []
    for r in sql.prompts():
        text = r["messages"][0]["content"].replace(
            "For repository zephyr-1 output model, effort and the requested value in that order. ", ""
        )
        text += "\n\nFilter to repository 'zephyr-1'. Return exactly three columns in order (model, effort, requested value). Do not output the repository. Include every observed model and effort setting in this repository even when nothing succeeded."
        rows.append({"id": "sql/" + r["id"], "messages": [{"role": "user", "content": text}]})
    arithmetic = data.prompts(POLICY / "transfer/results")
    for mode in MODES:
        for r in arithmetic:
            rows.append(
                {
                    "id": mode + "/" + r["id"],
                    "messages": [{"role": "user", "content": edit(r["messages"][0]["content"], mode)}],
                }
            )
    return rows


def hashes():
    out = {"selected": json.loads((FRESH / "results/weights.json").read_text())["selected"]}
    for seed in ("41", "42", "43"):
        for arm, digest in json.loads((POLICY / "verifier/results" / seed / "weights.json").read_text()).items():
            out[arm + "-" + seed] = digest
    return out


if __name__ == "__main__":
    dump_rows(Path(sys.argv[1]), requests())
