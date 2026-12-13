"""Prepare a matched 2x2 SFT pilot and two sealed wording probes."""

import argparse
import hashlib
import json
import random
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from ..evaluate import reference
from ..generate import dump_rows, export_training
from ..muse.prepare import render_training
from ..questions import messages
from ..spending import fingerprint, store_case
from ..spending_v2.data import HERE as V2
from ..spending_v2.data import varied_sql
from .design import FORMS, LAYOUTS, SPLITS, TRAIN

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def wording(task, form, side):
    contract = task["contract"]
    month = date.fromisoformat(contract["start_inclusive"]).strftime("%B %Y")
    return form[side].format(month=month, item=contract["product"])


def practice(corpus, root, snapshot):
    if fingerprint(corpus, "train") != json.loads((V2 / "fingerprints.json").read_text())["train"]:
        raise ValueError("Unexpected practice corpus")
    tasks = [json.loads(line) for line in (corpus / "train.jsonl").read_text().splitlines()]
    strata = defaultdict(list)
    for i, (item, whole) in enumerate(zip(tasks[::2], tasks[1::2], strict=True)):
        if item["pair"] != whole["pair"]:
            raise ValueError("Unmatched training twins")
        style = (i % 18 + i // 18) % 4
        strata[item["schema_family"], style].append((item, whole))
    if sorted(map(len, strata.values())) != [6] * 12:
        raise ValueError("Unexpected layout and SQL style distribution")
    rng = random.Random(407)
    rows = {"repeat": [], "rephrase": []}
    for (_, style), group in sorted(strata.items()):
        for anchor, pair in enumerate(rng.sample(group, 4)):
            for side, task in enumerate(pair):
                sql = varied_sql(task, style, bool(side))
                for fixture in task["fixtures"]:
                    if reference(corpus / fixture, sql) != reference(corpus / fixture, task["sql"]):
                        raise ValueError(f"Invalid practice target for {task['id']}")
                for view in range(4):
                    for name, form in (("repeat", anchor), ("rephrase", (anchor + view) % 4)):
                        rows[name].append(
                            {
                                **task,
                                "pair": f"{task['pair']}-view-{view}",
                                "sql": sql,
                                "question": wording(task, TRAIN[form], side),
                            }
                        )
    if Counter(t["sql"] for t in rows["repeat"]) != Counter(t["sql"] for t in rows["rephrase"]):
        raise ValueError("Unequal SQL target exposure")
    stats, hashes = {}, {}
    for name, examples in rows.items():
        data = root / name
        data.mkdir()
        export_training(data, examples, random.Random(362))
        expected = {arm: sha(data / (arm + ".jsonl")) for arm in ("paired", "vanilla")}
        dest = root / "inputs" / name
        stats[name] = render_training(data, dest, snapshot, expected)
        for arm in expected:
            hashes[f"{name}/{arm}.jsonl"] = sha(dest / (arm + ".jsonl"))
    tokens = [s["tokens"] for condition in stats.values() for s in condition.values()]
    if max(tokens) / min(tokens) > 1.025:
        raise ValueError("Unequal total-token budgets")
    return stats, hashes


def probe(root, split):
    rng = random.Random(f"paraphrase-study/1/{split}")
    # store_case checks the four databases against independent source-record totals.
    # This stem is replaced before any prompt is exported.
    placeholders = {split: [("{scope} {item} {month}", ("item", "whole"))]}
    rows = []
    for i in range(SPLITS[split][0]):
        pair = store_case(
            root, split, i, rng, splits=SPLITS, wording_sets=placeholders, layout_specs=LAYOUTS, tag="paraphrase-"
        )
        for j, form in enumerate(FORMS[split]):
            for side, t in enumerate(pair):
                metric = ("item", "whole")[side]
                group = f"{t['group']}-form-{j}"
                rows.append(
                    {
                        **t,
                        "id": f"{group}-{metric}",
                        "pair": group,
                        "style": f"form-{j}",
                        "template_family": f"{split}-form-{j}",
                        "question": wording(t, form, side),
                        "contract": {**t["contract"], "metric": metric},
                    }
                )
    # The shared scorer reads test.jsonl for any independently rooted quiz.
    dump_rows(root / "test.jsonl", rows)
    if split == "dev":
        dump_rows(root / "dev.jsonl", rows)
    rng.shuffle(rows)
    dump_rows(root / "prompts.jsonl", [{"id": t["id"], "messages": messages(t)} for t in rows])
    return {"quiz": fingerprint(root, split), "prompts": sha(root / "prompts.jsonl")}


def prepare(corpus, out, snapshot):
    if out.exists():
        raise FileExistsError(out)
    out.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp) / "experiment"
        root.mkdir()
        stats, hashes = practice(corpus, root, snapshot)
        seal = {"training": hashes, **{s: probe(root / s, s) for s in ("dev", "test")}}
        if seal != json.loads((HERE / "seal.json").read_text()):
            raise ValueError("Rebuilt study differs from the frozen inputs")
        (root / "tokens.json").write_text(json.dumps(stats, indent=2) + "\n")
        root.rename(out)
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("practice", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--snapshot", help="Local snapshot of the pinned Glimmer tokenizer")
    args = parser.parse_args()
    sys.stdout.write(json.dumps(prepare(args.practice, args.out, args.snapshot), indent=2) + "\n")
