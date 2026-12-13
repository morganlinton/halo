"""Compare expected values for every history over a finite set of attempt types."""

import itertools
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from .....evaluate import execute
from ..language import Schema, compile_query, projection

SCHEMA = Schema("logs", "agent", "task", "run_id", "won", "tokens")
REPEAT = "repeat_draws"


def alphabet(prices):
    if not prices or any(type(x) is not int or x <= 0 or x > 10**9 for x in prices):
        raise ValueError("Supply positive integer prices up to one billion")
    return [(ok, x) for x in sorted(set(prices)) for ok in (0, 1)]


def write(path, groups):
    if path.exists():
        raise FileExistsError(path)
    with closing(sqlite3.connect(path)) as db:
        db.execute(SCHEMA.ddl())
        for name, rows in groups.items():
            db.executemany("INSERT INTO logs VALUES(?,1,NULL,?,?)", [(name, *row) for row in rows])
        db.commit()


def blocks(root, types):
    # Each file contains two disjoint copies or slices of the alphabet. The worker
    # returns at most 400 values per file, below its 512-row ceiling.
    for i in range(0, len(types), 20):
        for j in range(0, len(types), 20):
            path = root / f"{i}-{j}.sqlite"
            left, right = types[i : i + 20], types[j : j + 20]
            write(path, {"A": left, "B": right})
            yield path, list(itertools.product(left, right))


def matrix(files, expr):
    sql = f"SELECT x.won,x.tokens,y.won,y.tokens,({expr}) FROM logs x CROSS JOIN logs y WHERE x.agent='A' AND y.agent='B'"
    values = {}
    for i in range(0, len(files), 8):
        batch = files[i : i + 8]
        results = execute([path for path, _ in batch], sql)
        for (_, expected), result in zip(batch, results, strict=True):
            rows = result.get("rows", [])
            if result.get("columns") != 5 or len(rows) != len(expected):
                raise ValueError("Cannot evaluate every draw: " + str(result.get("error", "shape")))
            seen = set()
            for a, x, b, y, v in rows:
                if type(v) not in (int, float) or not abs(v) <= 2**52 or int(v) != v:
                    raise ValueError("Only finite integer contributions up to 2**52 are supported")
                key = (a, x), (b, y)
                seen.add(key)
                values[key] = int(v)
            if seen != set(expected):
                raise ValueError("Missing or repeated draw")
    return values


def distinguish(types, left, right):
    """Return two attempts per agent on one ticket, or None if the identities hold."""
    m, f = left
    n, g = right
    if m == n:
        for a, b in itertools.product(types, repeat=2):
            if m == REPEAT:
                if f[a, b] + f[b, a] != g[a, b] + g[b, a]:
                    return {"A": [a, b], "B": [a, a]}
            elif f[a, b] != g[a, b]:
                return {"A": [a, a], "B": [b, b]}
        return None
    if n == REPEAT:
        f, g = g, f
    for a, b in itertools.product(types, repeat=2):
        if f[a, a] != g[a, b]:
            return {"A": [a, a], "B": [b, b]}
    for a, b in itertools.product(types, repeat=2):
        if f[a, b] + f[b, a] != f[a, a] + f[b, b]:
            return {"A": [a, b], "B": [a, a]}
    return None


def replay(path, groups, left, right):
    write(path, groups)

    def numbers(query):
        result = execute([path], compile_query(SCHEMA, query))[0]
        if result.get("columns") != 2 or len(result.get("rows", [])) != 2:
            raise ValueError("Could not replay witness")
        return dict(result["rows"])

    a, b = numbers(left), numbers(right)
    if a == b:
        raise ValueError("SQLite did not reproduce the difference")
    return {"attempts": groups, "left": a, "right": b}


def compare(prices, left, right, save=None):
    types = alphabet(prices)
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        files = list(blocks(root, types))

        def values(sql):
            mode, expr = projection(SCHEMA, sql)
            return mode, matrix(files, expr)

        groups = distinguish(types, values(left), values(right))
        witness = replay(save or root / "example.sqlite", groups, left, right) if groups else None
        return {
            "prices": sorted(set(prices)),
            "ordered_types": len(types) ** 2,
            "equal_in_exact_average": groups is None,
            "witness": witness,
        }
