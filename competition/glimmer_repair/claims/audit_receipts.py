"""Compare structured claims against trusted CI results. No dependencies or code execution."""

import argparse
import json
import sys
from pathlib import Path

ACTUAL = {"pass", "fail"}
OTHER = {"skip", "collected", "cancelled"}


def fields(row, names):
    if (
        not isinstance(row, dict)
        or set(row) != set(names.split())
        or any(not isinstance(v, str) or not v.strip() or v != v.strip() for v in row.values())
    ):
        raise ValueError("Expected nonempty string fields " + names)


def unique(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("Duplicate JSON key " + key)
        result[key] = value
    return result


def audit(claims, receipts):
    if not isinstance(claims, list) or not claims or not isinstance(receipts, list):
        raise ValueError("Supply at least one observation and an ordered list of receipts")
    keys = "build bundle platform test"
    latest = {}
    ids = set()
    for r in receipts:
        fields(r, keys + " id result")
        if r["id"] in ids or r["result"] not in ACTUAL | OTHER:
            raise ValueError("Repeated ID or unknown result")
        ids.add(r["id"])
        if r["result"] in ACTUAL:
            latest[tuple(r[k] for k in keys.split())] = r
    evidence = []
    seen = set()
    for claim in claims:
        fields(claim, keys + " expected")
        key = tuple(claim[k] for k in keys.split())
        if key in seen or claim["expected"] not in ACTUAL:
            raise ValueError("Repeated claim or unknown expectation")
        seen.add(key)
        hit = latest.get(key)
        status = "missing" if not hit else "match" if hit["result"] == claim["expected"] else "conflict"
        evidence.append({"claim": claim, "status": status, "receipt": hit})
    states = {r["status"] for r in evidence}
    verdict = "REFUTED" if "conflict" in states else "UNPROVEN" if "missing" in states else "VERIFIED"
    return {"verdict": verdict, "evidence": evidence}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("claim", type=Path)
    parser.add_argument("trusted_ci", type=Path)
    args = parser.parse_args()
    try:
        result = audit(*(json.loads(p.read_text(), object_pairs_hook=unique) for p in (args.claim, args.trusted_ci)))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    sys.stdout.write(json.dumps(result, indent=2) + "\n")
    return {"VERIFIED": 0, "REFUTED": 1, "UNPROVEN": 3}[result["verdict"]]


if __name__ == "__main__":
    raise SystemExit(main())
