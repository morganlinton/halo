"""Compare two short SQL rules and optionally save a four-attempt disagreement."""

import argparse
import json
import sys
from pathlib import Path

from .core import compare


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left")
    parser.add_argument("right")
    parser.add_argument("--prices", type=int, nargs="+", required=True)
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    result = compare(args.prices, args.left, args.right, args.save)
    sys.stdout.write(json.dumps(result, indent=2) + "\n")
    sys.exit(0 if result["equal_in_exact_average"] else 1)


if __name__ == "__main__":
    main()
