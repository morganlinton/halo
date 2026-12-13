"""Training-only practice distinguishing work items from shared build environments."""

import argparse
import random
import sqlite3
from contextlib import closing
from pathlib import Path

from ..evaluate import reference
from ..generate import dump_rows, export_training
from .workflows import PROMPT

FORMS = (
    "In {repo}, how many distinct {unit} had at least one passing run? Group by model and effort.",
    "For each model and effort in {repo}, count the unique {unit} represented among successful builds.",
    "Across the full {repo} history, give each {unit} one vote if any of its runs passed. How many votes per model and effort?",
)
UNITS = (("work items", "work items", "work item"), ("build environments", "build environments", "build environment"))
CASES = {
    "aligned": [(1, 1, 1), (2, 2, 1)],
    "shared": [(1, 1, 0), (1, 1, 1), (2, 1, 1), (3, 2, 0)],
    "multiple": [(1, 1, 1), (1, 2, 1), (1, 2, 1), (2, 3, 0)],
    "failed": [(1, 1, 0), (2, 1, 0)],
}


def generate(root, seed=812):
    root.mkdir(parents=True)
    rng = random.Random(seed)
    tasks = []
    for join_issue in (False, True):
        for neutral in (False, True):
            for form, stem in enumerate(FORMS):
                group = f"practice-{int(join_issue)}-{int(neutral)}-{form}"
                folder = root / group
                folder.mkdir()
                repo = f"orchid-{rng.randrange(10000)}"
                issue, env = ("ref_a", "ref_b") if neutral else ("work_id", "image_id")
                if neutral and form % 2:
                    issue, env = env, issue
                key, other = (issue, env) if join_issue else (env, issue)
                ddl = f"CREATE TABLE catalog({key} INTEGER PRIMARY KEY, label TEXT); CREATE TABLE builds(project TEXT,model TEXT,effort TEXT,{key} INTEGER REFERENCES catalog,{other} INTEGER,passed INTEGER);"
                notes = f"Each build is one attempt. Within a project, {issue} identifies the work item and {env} identifies the build environment. Either can repeat. A pass is 1. Use the full log."
                queries = [
                    f"SELECT model,effort,COUNT(DISTINCT CASE WHEN passed=1 THEN {col} END) FROM builds WHERE project='{repo}' GROUP BY model,effort"
                    for col in (issue, env)
                ]
                fixtures = []
                for case, events in CASES.items():
                    path = folder / f"{case}.sqlite"
                    fixtures.append(str(path.relative_to(root)))
                    records = []
                    for project in (repo, repo + "-old"):
                        for model, effort in (("Wren", "low"), ("Wren", "high"), ("Swift", "low")):
                            for i, e, ok in events:
                                passed = int(i == 1) if model == "Swift" and case != "failed" else ok
                                if project != repo:
                                    i, e, passed = i + 10, e + 10, 1
                                records.append((project, model, effort, i, e, passed))
                    rng.shuffle(records)
                    with closing(sqlite3.connect(path)) as db:
                        db.execute("PRAGMA foreign_keys=ON")
                        db.executescript(ddl)
                        keys = sorted({r[3 if join_issue else 4] for r in records})
                        db.executemany("INSERT INTO catalog VALUES (?,?)", [(k, f"entry-{k}") for k in keys])
                        db.executemany(
                            f"INSERT INTO builds(project,model,effort,{issue},{env},passed) VALUES (?,?,?,?,?,?)",
                            records,
                        )
                        db.commit()
                    groups = sorted({r[1:3] for r in records if r[0] == repo})
                    answers = []
                    for side, query in enumerate(queries):
                        expected = [
                            [m, e, len({r[3 + side] for r in records if r[:3] == (repo, m, e) and r[-1]})]
                            for m, e in groups
                        ]
                        if sorted(reference(path, query)["rows"]) != expected:
                            raise ValueError(f"Reference mismatch in {path}")
                        answers.append(expected)
                    if (answers[0] == answers[1]) != (case in ("aligned", "failed")):
                        raise ValueError(f"Unexpected contrast in {path}")
                for side, query in enumerate(queries):
                    unit = UNITS[side][form]
                    tasks.append(
                        {
                            "id": f"{group}-{side}",
                            "pair": group,
                            "group": group,
                            "topic": "identity",
                            "slot": None,
                            "ordered": False,
                            "schema_family": f"catalog-{key}-{other}",
                            "template_family": f"identity-{form}",
                            "schema": ddl + " " + notes,
                            "instruction": PROMPT,
                            "question": stem.format(repo=repo, unit=unit),
                            "sql": query,
                            "fixtures": fixtures,
                            "contract": {
                                "metric": "distinct " + unit + " with a pass",
                                "denominator": "none",
                                "repository": repo,
                                "date_bounds": "entire log",
                                "ties": "all observed model and effort groups",
                            },
                        }
                    )
    dump_rows(root / "practice.jsonl", tasks)
    export_training(root, tasks, rng)
    return tasks


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    generate(parser.parse_args().root)
