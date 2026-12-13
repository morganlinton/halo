"""Synthetic coding-agent telemetry with independently checked paired SQL metrics."""

import argparse
import json
import random
import sqlite3
from collections import defaultdict
from contextlib import closing
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from ..evaluate import reference
from ..generate import dump_rows, export_training
from ..questions import messages
from ..spending import fingerprint

HERE = Path(__file__).resolve().parent
PROMPT = """Write one read-only SQLite query for a coding-agent analyst. Return SQL only. Use the supplied schema. Check the unit of analysis, retry policy and denominator. Output three columns in order: model, effort, requested value. Include every observed setting for the requested repository, even if zero issues succeeded. Return counts as integers. Return ratios and cost averages rounded to four decimal places, NULL for a zero denominator. Row order does not matter."""
NOTES = """Each row of attempt data represents one billed try. Attempts start at 1 for each issue and setting, and stop at the first passing test run or after three tries. Flags are 0 or 1. Acceptance requires passing tests but a passing patch may be rejected. Costs are integer cents. Issue IDs are unique within a repository. Use the entire log."""
TOPICS = ("retry", "review", "cost", "rate")
METRICS = (
    ("issues passing on attempt one", "issues passing on any attempt"),
    ("issues with passing tests", "issues with an accepted patch"),
    ("all attempt cents per passing issue", "passing attempt cents per passing issue"),
    ("fraction of attempts passing", "fraction of issues ever passing"),
)
DENOMS = (
    ("none", "none"),
    ("none", "none"),
    ("distinct passing issues",) * 2,
    ("all attempts", "all attempted issues"),
)
WORDS = {
    "train": [
        (
            "For {repo}, report {metric} by model and effort.",
            (
                (
                    "how many issues passed tests on their first try",
                    "how many issues passed tests within the allowed tries",
                ),
                ("the number of issues with green tests", "the number of issues with accepted changes"),
                (
                    "total spend including failures divided by issues that passed",
                    "spend on passing attempts alone divided by issues that passed",
                ),
                (
                    "the fraction of all attempts that passed tests",
                    "the fraction of attempted issues that passed tests at least once",
                ),
            ),
        ),
        (
            "Break down {repo} by model and effort. {metric}",
            (
                (
                    "Count distinct issues solved without a retry, using tests as the success criterion.",
                    "Count distinct issues solved even if retries were needed, using tests as the success criterion.",
                ),
                (
                    "How many distinct issues produced a patch that passed tests?",
                    "How many distinct issues produced a patch that was accepted?",
                ),
                (
                    "What did each test-passing issue cost on average in cents if we charge every attempt, including permanently failed issues?",
                    "What did each test-passing issue cost on average in cents if we charge only attempts that passed?",
                ),
                (
                    "What share passed the tests when each try gets one vote?",
                    "What share passed the tests at least once when each issue gets one vote?",
                ),
            ),
        ),
        (
            "I need {metric} for each model and effort in {repo}.",
            (
                (
                    "a count of issues green on the initial submission",
                    "a count of issues green by the end of evaluation",
                ),
                (
                    "a count of issues that cleared automated verification",
                    "a count of issues whose patch was approved",
                ),
                (
                    "cents per issue that cleared tests, allocating the entire bill",
                    "cents per issue that cleared tests, allocating only charges for green runs",
                ),
                ("test successes divided by all executions", "issues with a test success divided by all issues tried"),
            ),
        ),
    ],
    "dev": [
        (
            "Audit the {repo} agent dashboard. For each model and effort, {metric}.",
            (
                (
                    "credit one issue for green tests only if no second chance was needed",
                    "credit one issue for green tests even after a second chance or later",
                ),
                (
                    "count tickets that satisfied the test suite regardless of review",
                    "count tickets whose changes reviewers accepted",
                ),
                (
                    "spread the full invoice over tickets with passing tests",
                    "spread just the charges for green executions over tickets with passing tests",
                ),
                (
                    "give the probability of green tests when sampling a logged try uniformly",
                    "give the probability of at least one green result when sampling an attempted ticket uniformly",
                ),
            ),
        ),
        (
            "In the {repo} evaluation, {metric}? Show each model and effort separately.",
            (
                (
                    "how many tasks cleared testing straight away",
                    "how many tasks cleared testing before attempts ran out",
                ),
                ("how many tasks reached a passing test result", "how many tasks reached acceptance"),
                (
                    "how many cents were spent across the campaign per task with passing tests",
                    "how many cents were spent on successful test runs per task with passing tests",
                ),
                (
                    "what proportion of individual runs cleared testing",
                    "what proportion of tasks tried cleared testing at some point",
                ),
            ),
        ),
    ],
    "test": [
        (
            "Prepare the engineering scorecard for {repo}. Split by model and effort and show {metric}.",
            (
                ("tickets that went green out of the gate, as a count", "tickets that ever went green, as a count"),
                (
                    "the tally of tickets with a test-clearing change",
                    "the tally of tickets with a reviewer-approved change",
                ),
                (
                    "the cost in cents of funding all runs per ticket that cleared testing",
                    "the cost in cents of funding green runs only per ticket that cleared testing",
                ),
                (
                    "the test pass fraction with a row per execution",
                    "the test pass fraction with one outcome per attempted ticket and any green run sufficient",
                ),
            ),
        ),
        (
            "For every model and effort used on {repo}, {metric}.",
            (
                (
                    "tell me how many issues passed the suite before retrying was necessary",
                    "tell me how many issues passed the suite with the full retry allowance available",
                ),
                (
                    "tell me how many issues met the automated test bar",
                    "tell me how many issues met the human acceptance bar",
                ),
                (
                    "divide the bill for all activity by the number of issues that got through testing",
                    "divide the bill for passing activity by the number of issues that got through testing",
                ),
                (
                    "measure green outcomes as a share of invocations",
                    "measure issues that eventually went green as a share of issues attempted",
                ),
            ),
        ),
    ],
}
# Each tuple describes the event table, optional dimension, join key, dimension
# fields and physical names for repo, model, effort, issue, ordinal, pass, accept, cost.
LAYOUTS = {
    "flat": ("attempts", "", "", (), "repo model effort issue try_no passed accepted cents"),
    "settings": (
        "runs",
        "profiles",
        "profile_id",
        (1, 2),
        "project engine depth ticket attempt_no tests_ok approved charge_cents",
    ),
    "billing": (
        "executions",
        "charges",
        "run_id",
        (7,),
        "repository agent reasoning task_id ordinal green merged billed_cents",
    ),
    "issues": (
        "events",
        "tickets",
        "ticket_key",
        (0, 3),
        "codebase model_name effort_level issue_ref try_index suite_ok accepted_patch spend_cents",
    ),
    "outcomes": (
        "calls",
        "verdicts",
        "call_key",
        (5, 6),
        "repo_name backend budget_mode problem pass_number tests_passed reviewer_yes fee_cents",
    ),
    "campaign": (
        "invocations",
        "campaigns",
        "campaign_key",
        (0, 1, 2),
        "source_repo system_name thinking work_id sequence_no verified adopted cost_cents",
    ),
    "attempt_meta": (
        "checks",
        "dispatch",
        "dispatch_id",
        (0, 1, 2, 3, 4),
        "project_name llm intensity bug_id try_number suite_pass human_accept price_cents",
    ),
}
SPLITS = {
    "train": (("flat", "settings", "billing"), 8, "cedar"),
    "dev": (("issues", "outcomes"), 2, "quartz"),
    "test": (("campaign", "attempt_meta"), 3, "zephyr"),
}


def schema(name):
    table, dim, key, indices, fields = LAYOUTS[name]
    names = fields.split()
    columns = [n + (" TEXT" if i < 4 else " INTEGER") for i, n in enumerate(names)]
    if not dim:
        return f"CREATE TABLE {table}(" + ",".join(columns) + ");", table, names
    left = ",".join(v for i, v in enumerate(columns) if i not in indices)
    right = ",".join(columns[i] for i in indices)
    ddl = f"CREATE TABLE {dim}({key} INTEGER PRIMARY KEY,{right}); CREATE TABLE {table}({key} INTEGER REFERENCES {dim},{left});"
    return ddl, f"{table} JOIN {dim} USING({key})", names


def write_db(path, name, rows):
    table, dim, _, indices, _ = LAYOUTS[name]
    with closing(sqlite3.connect(path)) as db:
        db.executescript(schema(name)[0])
        ids = {}

        def insert(target, values):
            db.execute(f"INSERT INTO {target} VALUES (" + ",".join("?" for _ in values) + ")", values)

        for row in rows:
            if dim:
                values = tuple(row[i] for i in indices)
                if values not in ids:
                    ids[values] = len(ids) + 1
                    insert(dim, (ids[values], *values))
                row = (ids[values], *(v for i, v in enumerate(row) if i not in indices))
            insert(table, row)
        db.commit()


def logs(rng, repo, kind):
    rows = []
    for project in (repo, repo + "-archive"):
        for j, (model, effort) in enumerate(
            (("Finch", "low"), ("Finch", "high"), ("Heron", "low"), ("Heron", "high"))
        ):
            for issue in range(7):
                first = rng.choice((0, 1, 2, 3))
                if kind == "simple":
                    first = 1
                elif kind == "none" or (kind == "mixed" and j == 3):
                    first = 0
                elif issue < 3:
                    first = (1, 2, 0)[issue]
                if project != repo:
                    first = 1
                accepted = kind == "simple" or (issue != 1 and rng.choice((True, False)))
                for n in range(1, (first or 3) + 1):
                    passed = n == first
                    rows.append(
                        (
                            project,
                            model,
                            effort,
                            f"bug-{issue}",
                            n,
                            int(passed),
                            int(passed and accepted),
                            rng.randint(2, 90),
                        )
                    )
    rng.shuffle(rows)
    return rows


def ratio(a, b):
    return None if not b else float((Decimal(a) / Decimal(b)).quantize(Decimal(".0001"), rounding=ROUND_HALF_UP))


def oracle(rows, repo, topic, side):
    groups = defaultdict(list)
    for project, m, e, *r in rows:
        if project == repo:
            groups[m, e].append(r)
    result = []
    for (m, e), runs in groups.items():
        green = [r for r in runs if r[2]]
        passed = len({r[0] for r in green})
        values = (
            (sum(r[1] == 1 for r in green), passed),
            (passed, sum(r[3] for r in runs)),
            (ratio(sum(r[4] for r in runs), passed), ratio(sum(r[4] for r in green), passed)),
            (ratio(len(green), len(runs)), ratio(passed, len({r[0] for r in runs}))),
        )
        result.append([m, e, values[topic][side]])
    return sorted(result)


def sql(name, repo, topic, side):
    _, source, fields = schema(name)
    project, m, e, issue, n, ok, accepted, cost = fields
    passed = f"COUNT(DISTINCT CASE WHEN {ok}=1 THEN {issue} END)"

    def divide(a, b):
        return f"ROUND(1.0*{a}/NULLIF({b},0),4)"

    expressions = (
        (f"COUNT(DISTINCT CASE WHEN {ok}=1 AND {n}=1 THEN {issue} END)", passed),
        (passed, f"COUNT(DISTINCT CASE WHEN {accepted}=1 THEN {issue} END)"),
        (divide(f"SUM({cost})", passed), divide(f"SUM(CASE WHEN {ok}=1 THEN {cost} ELSE 0 END)", passed)),
        (divide(f"SUM({ok})", "COUNT(*)"), divide(passed, f"COUNT(DISTINCT {issue})")),
    )
    return f"SELECT {m},{e},{expressions[topic][side]} FROM {source} WHERE {project}='{repo}' GROUP BY {m},{e}"


def generate(root, split):
    root.mkdir(parents=True)
    layouts, repeats, prefix = SPLITS[split]
    rng = random.Random("coding-workflows/v1/" + split)
    tasks = []
    for name in layouts:
        for i in range(repeats):
            repo = f"{prefix}-{i + 1}"
            group = f"{split}-{name}-{i}"
            folder = root / split / group
            folder.mkdir(parents=True)
            fixtures = {}
            for kind in ("simple", "mixed", "retries", "none"):
                path = folder / (kind + ".sqlite")
                rows = logs(rng, repo, kind)
                write_db(path, name, rows)
                fixtures[path.relative_to(root).as_posix()] = rows
            form = i % len(WORDS[split])
            stem, phrases = WORDS[split][form]
            for topic, label in enumerate(TOPICS):
                pair = group + "-" + label
                answers = []
                for side in (0, 1):
                    query = sql(name, repo, topic, side)
                    values = []
                    for f, rows in fixtures.items():
                        gold = oracle(rows, repo, topic, side)
                        if sorted(reference(root / f, query)["rows"]) != gold:
                            raise ValueError(f"Oracle disagreement {pair}/{f}")
                        values.append(gold)
                    answers.append(values)
                    tasks.append(
                        {
                            "id": f"{pair}-{side}",
                            "group": group,
                            "pair": pair,
                            "topic": label,
                            "slot": None,
                            "ordered": False,
                            "schema_family": name,
                            "template_family": f"{split}-{form}",
                            "schema": schema(name)[0]
                            + " "
                            + NOTES
                            + " In this log, "
                            + schema(name)[2][4]
                            + " is the attempt number and "
                            + schema(name)[2][6]
                            + " records reviewer acceptance.",
                            "question": stem.format(repo=repo, metric=phrases[topic][side]),
                            "sql": query,
                            "fixtures": list(fixtures),
                            "instruction": PROMPT,
                            "contract": {
                                "metric": METRICS[topic][side],
                                "denominator": DENOMS[topic][side],
                                "repository": repo,
                                "date_bounds": "entire log",
                                "ties": "all observed model and effort groups",
                                "zero_denominator": None,
                            },
                        }
                    )
                if answers[0][0] != answers[1][0] or answers[0][1] == answers[1][1]:
                    raise ValueError("Missing planned contrast")
    dump_rows(root / (split + ".jsonl"), tasks)
    if split == "train":
        export_training(root, tasks, random.Random(731))
    else:
        rng.shuffle(tasks)
        dump_rows(root / "prompts.jsonl", [{"id": t["id"], "messages": messages(t)} for t in tasks])
    return fingerprint(root, split)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("split", choices=SPLITS)
    args = parser.parse_args()
    if generate(args.root, args.split) != json.loads((HERE / "seal.json").read_text())[args.split]:
        raise ValueError("Frozen workflows changed")
