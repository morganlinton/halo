"""Rebuild records and independently replay archived scores without model downloads."""

import json
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path

from . import build, consistency, controls, ledger, reference, switch
from .score import interpret, read, report

HERE = Path(__file__).parent


def require(value, reason):
    if not value:
        raise ValueError(reason)


def artifact(path):
    return json.loads(path.read_text())


def sql_check(rows):
    # SQL EXCEPT drops repeat observations. Only the explicitly eligible fields enter the gold set.
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript("CREATE TABLE roster(id INTEGER); CREATE TABLE verdict(id INTEGER, eligible INTEGER);")
        for row in rows:
            db.execute("DELETE FROM roster")
            db.execute("DELETE FROM verdict")
            db.executemany("INSERT INTO roster VALUES (?)", [(i,) for i in row["roster"]])
            db.executemany(
                "INSERT INTO verdict VALUES (?,?)", [(i, v["valid"]) for v in row["feeds"].values() for i in v["ids"]]
            )
            gaps = {i for (i,) in db.execute("SELECT id FROM roster EXCEPT SELECT id FROM verdict WHERE eligible=1")}
            require(gaps == build.truth(row)[1], row["id"])


def verify():
    root = HERE / "results"
    require(consistency.table(root) == (root / "consistency.md").read_text(), "consistency")
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        for name, fn in [("frozen", build.build), ("switch", switch.build), ("combined", controls.prepare)]:
            require(fn(p / name) == artifact(HERE / (name + ".json")), name)
    for name in ("primary", "switch", "examples", "switch-examples", "ledger", "ledger-examples"):
        folder = root / name
        rows = (
            ledger.records()
            if name.startswith("ledger")
            else switch.records()
            if "switch" in name
            else build.corpus(True)
        )
        sql_check(rows)
        require(report(folder, rows) == artifact(folder / "scores.json"), name)
        for f in folder.glob("*.jsonl"):
            arm = f.stem.removeprefix("base-").split("-")[0]
            if arm in ("direct", "witness"):
                continue
            outputs = read(f)
            for row in rows:
                lists = {k: v["ids"] for k, v in row["feeds"].items()}
                _, gaps, selected = interpret(arm, outputs[row["id"]], row["roster"], lists)
                if selected is not None:
                    require(gaps == {i for i in row["roster"] if not any(i in lists[k] for k in selected)}, f.name)
    for arm, tokens in [
        ("direct", 33098),
        ("witness", 35668),
        ("sources", 36770),
        ("paired", 33962),
        ("shuffled", 33962),
    ]:
        for seed in build.SEEDS:
            folder = root / "primary" / f"{arm}-{seed}"
            state = artifact(folder / "trainer_state.json")
            require(
                state["global_step"] == 8 and state["log_history"][-1]["num_attended_tokens_seen"] == tokens,
                folder.name,
            )
            require(len(bytes.fromhex((folder / "adapter.sha256").read_text().split()[0])) == 32, "digest")
    require(
        {k: reference.baseline(rows) for k, rows in [("primary", build.corpus(True)), ("switch", switch.records())]}
        == artifact(root / "reference.json"),
        "reference",
    )


if __name__ == "__main__":
    verify()
