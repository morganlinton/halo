"""A restricted SQL projection over two virtual draw tables. No answer key enters compilation."""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Schema:
    table: str
    agent: str
    task: str
    run: str
    win: str
    cost: str

    def __post_init__(self):
        names = vars(self).values()
        if not all(re.fullmatch("[A-Za-z_][A-Za-z_0-9]*", n) for n in names) or len({n.lower() for n in names}) != 6:
            raise ValueError("Use six distinct simple identifiers")

    def ddl(self):
        return f"CREATE TABLE {self.table}({self.agent} TEXT,{self.task} INTEGER,{self.run} INTEGER PRIMARY KEY,{self.win} INTEGER,{self.cost} INTEGER)"

    def join(self, mode):
        if mode not in ("repeat_draws", "switch_draws"):
            raise ValueError("Unknown relation")
        op = "=" if mode == "repeat_draws" else "<>"
        a, k, r = self.agent, self.task, self.run
        return f"FROM {self.table} x JOIN {self.table} y ON x.{k}=y.{k} AND x.{a}{op}y.{a} AND x.{r}<>y.{r}"

    def fields(self):
        return {"ok1": "x." + self.win, "ok2": "y." + self.win, "cost1": "x." + self.cost, "cost2": "y." + self.cost}

    def aggregate(self, mode, expr):
        return f"SELECT starter,AVG(v) FROM (SELECT x.{self.agent} AS starter,x.{self.task},AVG(1.0*({expr})) AS v {self.join(mode)} GROUP BY x.{self.agent},x.{self.task}) GROUP BY starter"


TOKEN = re.compile(r"\s+|[a-zA-Z_][a-zA-Z_0-9]*|\d+(?:\.\d+)?|<>|!=|<=|>=|[-+*/%=<>() ,]")
WORDS = set("case when then else end and or not between abs min max round true false".split())


def compile_query(schema, text):
    """Expand one projection. SQLite checks syntax in the isolated executor."""
    mode, expr = projection(schema, text)
    return schema.aggregate(mode, expr)


def projection(schema, text):
    """Validate and map the expression to the two joined row aliases."""
    if len(text) > 4096 or any(x in text for x in ("--", "/*", "*/")):
        raise ValueError("Unsupported projection")
    match = re.fullmatch(
        r"\s*select\s+(.+?)\s+from\s+(repeat_draws|switch_draws)\s*;?\s*", text, re.I | re.S | re.ASCII
    )
    if not match:
        raise ValueError("Expected one draw projection")
    expr, mode = match.groups()
    parts = TOKEN.findall(expr)
    if "".join(parts) != expr or len(parts) > 512:
        raise ValueError("Unsupported expression")
    fields = schema.fields()
    out = []
    depth = 0
    for part in parts:
        token = part.lower()
        if token == "(":
            depth += 1
        if token == ")":
            depth -= 1
        if depth < 0 or depth > 30 or (token == "," and depth == 0):
            raise ValueError("Expected one expression")
        if (token[0].isalpha() or token[0] == "_") and token not in WORDS and token not in fields:
            raise ValueError("Unknown name")
        out.append(fields.get(token, token))
    if depth:
        raise ValueError("Unclosed parenthesis")
    return mode.lower(), "".join(out)
