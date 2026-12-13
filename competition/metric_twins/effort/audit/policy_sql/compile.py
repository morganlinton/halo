"""Translate a single draw projection to inspectable SQLite. This command never executes SQL."""

import argparse
import sys

from .language import Schema, compile_query


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "names", nargs=6, help="table, agent, task, unique run, binary success and token columns, in that order"
    )
    args = parser.parse_args()
    try:
        sql = compile_query(Schema(*args.names), sys.stdin.read(4097))
    except ValueError as exc:
        parser.error(str(exc))
    sys.stdout.write(sql + "\n")


if __name__ == "__main__":
    main()
