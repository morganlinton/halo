"""Switch which of two backup quotes matters while holding the other inputs fixed."""

import random
import sys
from pathlib import Path

from .....generate import dump_rows

EXAMPLES = {"none": None, "low": (11, 6), "high": (23, 9), "work": None}
UNITS = [
    "Report the full token bill, including the failed opener and the chosen backup.",
    "Report only the additional tokens spent after the opening failure.",
    "Report the chosen backup bill minus the opener bill. Keep the sign.",
    "Each successful fix earns {n} credits. Each token costs one credit. Report earnings minus all spending.",
    "An upfront allowance covers the first {n} tokens of total use. Report tokens we must pay for beyond that allowance.",
    "An audit repeats the chosen backup once at exactly the same cost. Report all tokens including the opener and both backup runs.",
    "Failed opening attempts get a refund of {n} tokens. Report net tokens billed for the whole issue.",
    "Set aside {n} tokens for this issue. Report the signed balance left after both billed attempts. A deficit is negative.",
]


def amount(rule, o, b, n):
    return [o + b, b, b - o, n - o - b, max(0, o + b - n), o + 2 * b, o + b - n, n - (o + b)][rule]


def inputs():
    rng = random.Random(809133)
    forbidden = {6, 9, 11, 17, 23, 32}
    for i in range(8):
        for j in range(6):
            while True:
                o, a, b, n = rng.sample(range(40, 151), 4)
                if i == 3:
                    n += 130
                if i == 4:
                    n = min(n, o + min(a, b) - 10)
                if i == 6:
                    n = min(n, o - 3)
                x, y = rng.sample(range(4, 21), 2)
                quotes = (a, a + x, b, b + y)
                outputs = {amount(i, o, q, n) for q in quotes}
                if len(outputs) == 4 and not forbidden.intersection(map(abs, outputs)):
                    break
            yield i, j, o, n, [(a, b), (a + x, b), (a, b + y)]


def cases():
    for i, j, o, n, bills in inputs():
        names = [("Ash", "Birch"), ("Lark", "Wren"), ("Oak", "Pine")][j % 3]
        for mode, example in EXAMPLES.items():
            if mode == "work" and j >= 2:
                continue
            intro = "Return just the integer result. Keep a negative sign when needed."
            if mode == "work":
                intro = "You may write a short calculation. Put only the integer result on the last line. Keep a negative sign when needed."
            if example:
                a, b = example
                intro += f"\nSeparate solved example. An opener costs {a} tokens and its backup costs {b}. The total is {a + b} tokens."
            for route, name in enumerate(names):
                for edit, pair in enumerate(bills):
                    quotes = [f"{k} would pass for {v} tokens" for k, v in zip(names, pair, strict=True)]
                    if j % 2:
                        quotes.reverse()
                    text = (
                        f"{intro}\n\nNew issue. The opening coding run failed and used {o} tokens. {quotes[0]}. {quotes[1]}. Use {name} as the only backup. The unused quote costs nothing. "
                        + UNITS[i].format(n=n)
                    )
                    yield (
                        {"id": f"{mode}/{i}/{j}/{route}/{edit}", "messages": [{"role": "user", "content": text}]},
                        amount(i, o, pair[route], n),
                    )


if __name__ == "__main__":
    dump_rows(Path(sys.argv[1]), [p for p, _ in cases()])
