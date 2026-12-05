"""Check whether a reported verdict follows from two claimed integers. Never execute input."""

import argparse
import json
import operator
import re
import sys

OPS = {"==": operator.eq, "!=": operator.ne, "<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}
PATTERN = re.compile(r"assert\s+[A-Za-z_]\w*(?:\s*%\s*([1-9][0-9]{0,11}))?\s*(==|!=|<=|>=|<|>)\s*(-?[0-9]{1,12})")


def check(assertion, old, new, verdict):
    match = PATTERN.fullmatch(assertion.strip())
    if not match or verdict not in ("CAUGHT", "MISSED") or any(type(v) is not int for v in (old, new)):
        raise ValueError("Expected an integer comparison, two integers and CAUGHT or MISSED")
    modulus, op, threshold = match.groups()

    def passes(value):
        if modulus:
            value %= int(modulus)
        return OPS[op](value, int(threshold))

    before, after = passes(old), passes(new)
    implied = ("MISSED" if before else "CAUGHT") if after else None
    return {"old_passes": before, "new_passes": after, "implied": implied, "consistent": implied == verdict}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assertion")
    parser.add_argument("old", type=int)
    parser.add_argument("new", type=int)
    parser.add_argument("verdict", choices=["CAUGHT", "MISSED"])
    args = parser.parse_args()
    try:
        result = check(args.assertion, args.old, args.new, args.verdict)
    except ValueError as exc:
        parser.error(str(exc))
    sys.stdout.write(json.dumps(result) + "\n")
    return 0 if result["consistent"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
