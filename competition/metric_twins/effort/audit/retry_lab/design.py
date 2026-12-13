"""Counterfactual retry policies on recorded runs. Uniform ordered draws within a task."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Schema:
    table: str
    agent: str
    task: str
    run: str
    win: str
    cost: str
    split: bool = False

    def tables(self):
        cols = f"{self.agent} TEXT,{self.task} INTEGER,{self.run} INTEGER"
        facts = f"{self.win} INTEGER,{self.cost} INTEGER"
        if self.split:
            return [f"{self.table}({cols})", f"usage({self.run} INTEGER,{facts})"]
        return [f"{self.table}({cols},{facts})"]

    def ddl(self):
        return ", ".join(self.tables()) + (f" joined one to one on {self.run}" if self.split else "")

    def source(self):
        return f"(SELECT * FROM {self.table} JOIN usage USING({self.run}))" if self.split else self.table

    def prompt(self, q, test):
        setup = (
            "An engineering team is pricing a retry policy from past runs. For each task sample two distinct recorded runs in random order, uniformly without replacement. Ignore chronological order. Unless stated otherwise, give each task equal weight within an agent."
            if test
            else "For each agent and task draw two different attempts uniformly in order without replacement. Average over the ordered draws, then weight tasks equally for that agent unless asked otherwise."
        )
        return f"""Output one read-only SQLite query only. Report two columns, agent identifier and requested metric, exactly once per agent. No rounding. {setup} Every agent-task has at least two attempts. You can self-join on the same agent and task with different run IDs, then aggregate. Keep agents separate and use real division.
{self.ddl()}. Agent is {self.agent}, task is {self.task}, globally unique run ID is {self.run}, {self.win} is binary success and {self.cost} is positive tokens consumed.
{q}"""


NAMES = [
    ("bot", "issue", "seq", "ok", "tokens"),
    ("engine", "job", "rid", "green", "spend"),
    ("worker", "ticket", "event_id", "passed", "units"),
]
TRAIN = [
    Schema(t, *NAMES[i % 3], i % 4 == 0)
    for i, t in enumerate(
        "builds patches runs repairs attempts fixes trials actions checks merges replays jobs".split()
    )
]
TEST = [
    Schema("executions", "assistant", "assignment", "sample", "solved", "usage_count"),
    Schema("submissions", "system_id", "challenge", "trace", "accepted", "bill", True),
    Schema("observations", "candidate", "problem", "draw_id", "success", "token_count"),
]

# Expressions apply to one ordered draw. Uppercase placeholders are replaced with qualified columns.
LESSONS = [
    ("Chance of a win on the first attempt alone.", "X"),
    ("Chance of at least one win if a failure gets one retry.", "(X OR Y)"),
    ("Expected tokens for a single attempt.", "A"),
    ("Expected tokens if we retry once after failure and stop on success.", "A+(1-X)*B"),
    ("Expected tokens when both attempts always run.", "A+B"),
    ("Chance the retry rescues an initial failure, per assigned task, counting initial successes as zero.", "(1-X)*Y"),
    ("Expected additional tokens spent on a retry after failure, zero if no retry.", "(1-X)*B"),
    ("Probability both attempts succeed.", "X*Y"),
    ("Probability neither succeeds.", "(1-X)*(1-Y)"),
    ("Expected number of attempts when only failures trigger one retry.", "2-X"),
    ("Expected tokens wasted on an unsuccessful first attempt, zero for a pass.", "(1-X)*A"),
    ("Expected tokens avoided by skipping the second attempt after an initial win, zero otherwise.", "X*B"),
]
QUESTIONS = [
    ("We only get one shot. What fraction would we solve in expectation?", "X"),
    ("We get a second shot only when the first misses. What fraction would we solve by the end?", "(X OR Y)"),
    ("What token bill should we expect if we launch both jobs in parallel and pay for both?", "A+B"),
    ("What token bill should we expect if the backup launches only after a miss?", "A+(1-X)*B"),
    (
        "What is the expected extra token spend of adding a fallback to a one-shot system, per incoming task including those that skip it?",
        "(1-X)*B",
    ),
    (
        "What is the expected saving from cancelling the backup on success compared with always paying for both, including zero savings?",
        "X*B",
    ),
    (
        "What share of incoming work is rescued by the second try after an initial miss? Count all incoming tasks in the denominator.",
        "(1-X)*Y",
    ),
    ("What share of incoming work is still unsolved after both opportunities?", "(1-X)*(1-Y)"),
    (
        "Only retry failures when the first run used at most 5000 tokens. What is the expected total bill?",
        "A+(1-X)*(A<=5000)*B",
    ),
    (
        "Only retry failures when the first run used strictly fewer than 5000 tokens. What is the expected total bill?",
        "A+(1-X)*(A<5000)*B",
    ),
    (
        "A solve is worth 10000 units and each token costs one unit. Expected net value if we stop after one run?",
        "10000*X-A",
    ),
    (
        "A solve is worth 10000 units and each token costs one unit. Expected net value if we retry failures once? Pay for every executed run and reward a solve only once.",
        "10000*(X OR Y)-A-(1-X)*B",
    ),
    (
        "When retrying failures once, what is the chance of solving within a total bill of 8000 tokens inclusive? Count every task, with zero for exceeding the budget.",
        "(X OR Y)*(A+(1-X)*B<=8000)",
    ),
    (
        "When always launching both, what is the chance of solving at least once within a total bill of 8000 tokens inclusive? Count every task, with zero for exceeding the budget.",
        "(X OR Y)*(A+B<=8000)",
    ),
    (
        "We retry after success solely to verify it. What is the expected token spend on successful verifications alone, zero when skipped or unsuccessful?",
        "X*Y*B",
    ),
    (
        "We retry after success solely to verify it. What is the expected token spend on failed verifications alone, zero when skipped or successful?",
        "X*(1-Y)*B",
    ),
]


def query(layout, expr, arm):
    a, k, r = layout.agent, layout.task, layout.run
    source = layout.source()
    value = expr.translate(
        str.maketrans(
            {"X": "x." + layout.win, "Y": "y." + layout.win, "A": "x." + layout.cost, "B": "y." + layout.cost}
        )
    )
    joined = f"FROM {source} x JOIN {source} y ON x.{a}=y.{a} AND x.{k}=y.{k} AND x.{r}<>y.{r}"
    if arm == "nested":
        return f"SELECT agent,AVG(task_value) FROM (SELECT x.{a} AS agent,x.{k} AS task,AVG(1.0*({value})) AS task_value {joined} GROUP BY x.{a},x.{k}) GROUP BY agent"
    return f"WITH draws AS (SELECT x.{a} AS agent,x.{k} AS task,({value}) AS value {joined}), tasks AS (SELECT agent,task,AVG(1.0*value) AS task_value FROM draws GROUP BY agent,task) SELECT agent,AVG(task_value) FROM tasks GROUP BY agent"
