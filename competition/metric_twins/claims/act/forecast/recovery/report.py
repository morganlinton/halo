"""Replay every outage trajectory, keeping blocked work separate from completed repairs."""

import gzip
import json
import sys
import tempfile
from pathlib import Path

from ..scale.report import contrast
from .run import score
from .world import ARMS, ROOT, SEEDS


def summarize(root):
    families = {r["id"]: r["family"] for r in json.loads((ROOT / "test.json").read_text())}
    arms = {arm: {} for arm in ARMS}
    runs = {}
    for name in ["base", *(f"{a}-{s}" for a in ARMS for s in SEEDS)]:
        folder = root / name
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "actions.jsonl"
            path.write_bytes(gzip.decompress((folder / "actions.jsonl.gz").read_bytes()))
            result = score(path)
        pairs = result.pop("pairs")
        runs[name] = result
        if name != "base":
            result["adapter"] = (folder / "weights.sha256").read_text().strip()
            arm, seed = name.split("-")
            arms[arm][int(seed)] = {
                k: {"whole_pair": int(v["success"] == 24), "false_done": v["false_done"]} for k, v in pairs.items()
            }
    return {"runs": runs, "primary": contrast(arms["ordinary"], arms["retry"], families)}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(ROOT / "results"), sort_keys=True, indent=2) + "\n")
