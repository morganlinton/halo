"""Paired engineering questions. Each tuple gives a request, a short contract and executable SQL."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Layout:
    table: str
    agent: str
    task: str
    good: str
    total: str
    kind: str = "summary"

    def schema(self):
        t, a, k, g, n = self.table, self.agent, self.task, self.good, self.total
        if self.kind == "raw":
            return f"{t}({a} TEXT,{k} INTEGER,{g} INTEGER). Each row is a trial. The binary {g} is one for success."
        if self.kind == "join":
            return f"{t}({a} TEXT,{k} INTEGER,code INTEGER UNIQUE) joins outcomes(code INTEGER PRIMARY KEY,{g} INTEGER,{n} INTEGER) one to one. Each joined row is a task summary."
        return f"{t}({a} TEXT,{k} INTEGER,{g} INTEGER,{n} INTEGER). Each row summarizes one task for one agent."

    def source(self):
        t, a, k, g, n = self.table, self.agent, self.task, self.good, self.total
        if self.kind == "raw":
            return f"(SELECT {a},SUM({g}) AS w,COUNT(*) AS n FROM {t} GROUP BY {a},{k})"
        wins = f"({n}-{g})" if self.kind == "loss" else g
        join = " JOIN outcomes USING(code)" if self.kind == "join" else ""
        return f"(SELECT {a},{wins} AS w,{n} AS n FROM {t}{join})"

    def prompt(self, q, quiz):
        meaning = (
            ""
            if self.kind == "raw"
            else f" {self.good} counts {'failures' if self.kind == 'loss' else 'successes'}. {self.total} counts all trials."
        )
        header = (
            "Write one read-only SQLite query. Return SQL only. Give one row for every agent, with its identifier and the requested value. Keep full precision. Check the unit, denominator and eligibility."
            if not quiz
            else "Supply a single read-only SQLite query as your entire answer. Report every observed agent exactly once, identifier first and metric second. Never round. Use floating point for fractions. Check what receives equal weight and which observations qualify."
        )
        return f"{header}\n{self.schema()}{meaning} Agent is {self.agent}. Task is {self.task}. Each agent has at least one task. Every task has at least three trials per participating agent. A draw samples distinct recorded trials uniformly without replacement.\n{q}"


TRAIN = [
    Layout(t, a, k, g, n, kind)
    for t, (a, k, g, n), kind in zip(
        "builds reviews checks patches runs fixes merges edits suites attempts lintlogs deploys".split(),
        [
            ("bot", "issue", "passed", "tries"),
            ("tool", "ticket", "accepted", "seen"),
            ("engine", "job", "bad", "runs"),
            ("model", "bug", "fixed", "tests"),
            ("worker", "case_id", "ok", "tries"),
            ("bot", "issue", "misses", "attempts"),
        ]
        * 2,
        ["summary", "raw", "loss", "join", "summary", "loss", "raw", "join", "loss", "summary", "raw", "loss"],
        strict=True,
    )
]
QUIZ = [
    Layout("verification", "runner", "spec", "green", "invocations"),
    Layout("dispatch", "policy", "request", "landed", "unused", "raw"),
    Layout("triage", "planner", "incident", "unresolved", "visits", "loss"),
    Layout("inspection", "variant", "artifact", "clean", "observations", "join"),
]
# Vary wording separately from schema and never supply the contract at inference.
TRAIN_WORDS = [
    (
        "Share of successful trials across the whole agent log.",
        "Mean of the task success fractions, one vote per task.",
    ),
    (
        "Average chance that two draws contain a success, weighting tasks equally.",
        "Average chance that both draws succeed, weighting tasks equally.",
    ),
    (
        "Across equally weighted tasks, probability two draws disagree.",
        "Across equally weighted tasks, probability two draws agree.",
    ),
    ("Count all failed trials.", "Count failures only on tasks with no successes."),
    ("Share of tasks with successes strictly above half.", "Share of tasks with successes at least half."),
    ("Fraction of tasks ever solved.", "Fraction of tasks always solved."),
    (
        "Expected share of successes when choosing a trial uniformly among all trials.",
        "Expected share of successes when first choosing a task uniformly and then a trial from it.",
    ),
    (
        "For each task draw twice. Average the chance of zero successes over tasks.",
        "For each task draw twice. Average the chance of exactly one success over tasks.",
    ),
]
QUIZ_WORDS = [
    (
        "A random invocation from this agent’s entire workload is inspected. How likely is a pass?",
        "A random assignment is picked first, then a random invocation on it. How likely is a pass?",
    ),
    (
        "Give each assignment the same influence. If we replay a sample of two recorded tries, how likely is it that we have something usable, meaning one or more successes?",
        "Give each assignment the same influence. If we replay a sample of two recorded tries, how likely is it that we can demonstrate success twice?",
    ),
    (
        "Sample an assignment uniformly, then two of its tries. How likely is a split verdict?",
        "Sample an assignment uniformly, then two of its tries. How likely is a unanimous verdict, good or bad?",
    ),
    (
        "What is the total volume of unsuccessful work in individual invocations?",
        "How many unsuccessful invocations belong to assignments that remained completely unsolved?",
    ),
    (
        "What proportion of assignments have a winning majority, excluding dead heats?",
        "What proportion of assignments have a winning majority or a dead heat?",
    ),
    (
        "What proportion of assignments have at least one documented win?",
        "What proportion of assignments have a spotless record?",
    ),
    (
        "Among assignments with a success, average their failure fractions equally. Use zero if none qualify.",
        "Among assignments with a success, pool their trials and report the fraction that failed. Use zero if none qualify.",
    ),
    (
        "For a uniformly chosen assignment, what is the chance of three successes in a sample of three tries?",
        "For a uniformly chosen assignment, what is the chance of at least one success in a sample of three tries?",
    ),
]
D = "(n*(n-1))"
NONE = f"1.0*(n-w)*(n-w-1)/{D}"
MIX = f"2.0*w*(n-w)/{D}"
COMMON = [
    (
        ("pool all attempts, wins over trials", "1.0*SUM(w)/SUM(n)"),
        ("one vote per task, average its win rate", "AVG(1.0*w/n)"),
    ),
    (
        ("one vote per task, complement of two failures without replacement", f"AVG(1-{NONE})"),
        ("one vote per task, two successes without replacement", f"AVG(1.0*w*(w-1)/{D})"),
    ),
    (
        ("one vote per task, either order of a win and loss", f"AVG({MIX})"),
        ("one vote per task, complement of a split draw", f"AVG(1-{MIX})"),
    ),
    (
        ("sum lost attempts across every task", "SUM(n-w)"),
        ("sum lost attempts on never solved tasks, include zero", "SUM(CASE WHEN w=0 THEN n ELSE 0 END)"),
    ),
    (
        ("fraction of tasks above half, exclude ties", "AVG(2*w>n)"),
        ("fraction of tasks at or above half, include ties", "AVG(2*w>=n)"),
    ),
    (("fraction of tasks with any win", "AVG(w>0)"), ("fraction of tasks with no loss", "AVG(w=n)")),
]
TRAIN_RULES = COMMON + [COMMON[0], (("equal tasks, two losses without replacement", f"AVG({NONE})"), COMMON[2][0])]
QUIZ_RULES = COMMON + [
    (
        ("", "COALESCE(AVG(CASE WHEN w>0 THEN 1.0*(n-w)/n END),0)"),
        ("", "COALESCE(1.0*SUM(CASE WHEN w>0 THEN n-w END)/SUM(CASE WHEN w>0 THEN n END),0)"),
    ),
    (("", "AVG(1.0*w*(w-1)*(w-2)/(n*(n-1)*(n-2)))"), ("", "AVG(1-1.0*(n-w)*(n-w-1)*(n-w-2)/(n*(n-1)*(n-2)))")),
]


def query(layout, rule, arm):
    note, expr = rule
    if arm == "neutral":
        note = "return one value for every agent, keep full precision"
    comment = "" if arm == "direct" else f"/* {note} */ "
    return f"SELECT {comment}{layout.agent}, {expr} FROM {layout.source()} GROUP BY {layout.agent}"


ALTERNATE = [
    (
        "Divide successes by total attempts for this engine.",
        "Compute success per ticket first and average those numbers.",
    ),
    (
        "Pick a task uniformly and sample two trials. Probability of avoiding a double loss?",
        "Pick a task uniformly and sample two trials. Probability of back-to-back wins?",
    ),
    (
        "Mean over tasks of the odds expressed as a probability that a two-trial sample has one of each result.",
        "Mean over tasks of the probability that a two-trial sample has matching results.",
    ),
    (
        "How many attempts failed, even if a later retry worked?",
        "How many attempts failed on tasks that never worked?",
    ),
    ("Fraction of tasks where wins outnumber losses.", "Fraction of tasks where wins equal or outnumber losses."),
    ("What share of tasks have a nonzero success count?", "What share of tasks have a zero failure count?"),
    (
        "Pool attempts and report the win fraction.",
        "Report the unweighted mean across tasks of wins divided by attempts.",
    ),
    (
        "Choose a task uniformly and draw twice. Chance both fail?",
        "Choose a task uniformly and draw twice. Chance one fails and one succeeds?",
    ),
]
