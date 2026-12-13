"""Compare restricted offline behavior with the running Python standard library."""

import datetime
import inspect
import ipaddress
import json
import math
import re
import statistics
import sys
from pathlib import PurePosixPath
from urllib.parse import parse_qsl

from .world import CASES, VERSIONS, output

CALLABLES = (
    lambda x: PurePosixPath(x).suffix,
    parse_qsl,
    re.escape,
    lambda x: str(ipaddress.IPv4Address(x)),
    lambda x: datetime.date.fromisoformat(x).isoformat(),
    bytes.fromhex,
    statistics.mode,
    math.factorial,
    int,
    lambda x: x.replace("a", "b", count=1),
    json.loads,
    lambda x: list(reversed(x)),
)


def check():
    count = 0
    for f, fn in enumerate(CALLABLES):
        version = int(sys.version_info[:3] >= tuple(map(int, VERSIONS[f][1].split("."))))
        # The separator change also shipped in patch releases of older branches.
        if f == 1:
            version = int("separator" in inspect.signature(parse_qsl).parameters)
        for x in CASES[f]:
            try:
                result = None if x is None else fn(x)
            except (TypeError, ValueError) as exc:
                result = {"raises": type(exc).__name__}
            if result != output(f, version, x):
                raise ValueError((f, x, result))
            count += 1
    return {"python": sys.version.split()[0], "fixtures": count}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(check()) + "\n")
