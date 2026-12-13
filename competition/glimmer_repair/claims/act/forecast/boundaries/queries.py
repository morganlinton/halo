"""Follow up observed differences with version-specific documentation and regression reports."""

import json
import sys
from pathlib import Path


def transitions(root):
    versions = [json.loads((root / f"{minor}.json").read_text()) for minor in range(9, 15)]
    for before, after in zip(versions[:-1], versions[1:], strict=True):
        for api, old in before["results"].items():
            new = after["results"][api]
            if old[0] != new[0] or old[0][1][0] == "raises":
                continue
            for left, right in zip(old[1:], new[1:], strict=True):
                if left[0] != right[0]:
                    raise ValueError("Different inputs across interpreters")
                if left[1] != right[1]:
                    yield api, before["version"], after["version"], old[0], left, right


def followups(root):
    for api, old, new, _, left, right in transitions(root):
        example = left[0]
        yield f"site:docs.python.org/{old.rsplit('.', 1)[0]}/library Python {api} behavior for {example} exceptions"
        yield f"site:docs.python.org/{new.rsplit('.', 1)[0]}/library Python {api} behavior for {example} return value"
        yield f"site:github.com/python/cpython/issues {api} {example} {old} to {new} compatibility regression"
        yield f"site:github.com/python/cpython {api} regression test for {example} {right[1][0]} backport"
        yield f"site:docs.python.org whatsnew {api} {example} changed from {left[1]} to {right[1]} migration"


def audit_queries(root):
    changes = sorted({(api, old, new) for api, old, new, *_ in transitions(root)})
    for api, old, new in changes:
        yield f"Python {api} CPython {old} versus {new} first changed release and patch backports site:docs.python.org"
        yield f"Python {api} CPython {old} versus {new} compatibility workaround and regression tests site:github.com/python/cpython"


def compatibility_queries(root):
    # Prioritize APIs with more observed disagreements, breaking ties by name.
    counts = {}
    for api, *_ in transitions(root):
        counts[api] = counts.get(api, 0) + 1
    for api in sorted(counts, key=lambda a: (-counts[a], a)):
        yield f"site:github.com/python/cpython/issues {api} backwards compatibility regression minimal test workaround"


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--audit", action="store_true")
    parser.add_argument("--compatibility", action="store_true")
    args = parser.parse_args()
    queries = audit_queries(args.root) if args.audit else followups(args.root)
    if args.compatibility:
        queries = compatibility_queries(args.root)
    sys.stdout.write("\n".join(dict.fromkeys(queries)) + "\n")
