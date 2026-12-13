"""Build validation-only migration tickets from measured interpreter disagreements."""

import argparse
import ast
import hashlib
import json
import os
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

from .mine import ROOT, allowed
from .queries import transitions

PINS = ("3.9.25", "3.10.22", "3.11.17", "3.12.15", "3.13.17", "3.14.10")


def measure(destination, interpreters):
    if len(interpreters) != len(PINS):
        raise ValueError("Supply one interpreter per recorded pin in order")
    destination.mkdir(parents=True, exist_ok=True)
    for minor, (version, binary) in enumerate(zip(PINS, interpreters, strict=True), 9):
        command = [binary, "-S", str(ROOT / "native.py")]
        rows = []
        for seed in ("17", "71"):
            env = dict(os.environ, PYTHONHASHSEED=seed, PYTHONPATH="", TZ="UTC", LC_ALL="C")
            rows.append(json.loads(subprocess.check_output(command, env=env)))
        if rows[0] != rows[1] or rows[0]["version"] != version:
            raise ValueError(f"Unstable results or wrong interpreter for {version}")
        (destination / f"{minor}.json").write_text(json.dumps(rows[0], sort_keys=True, indent=2) + "\n")


def expressions():
    tree = ast.parse((ROOT / "native.py").read_text())
    table = next(n.value for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == "CASES")
    return {k.value: ast.unparse(v.elts[0].body) for k, v in zip(table.keys, table.values, strict=True)}


def category(url):
    path = urlsplit(url).path
    if "github.com" in url:
        if "/issues/" in path:
            return "issue"
        if "/pull/" in path:
            return "change"
        return "source"
    return "release" if "/whatsnew/" in path else "reference"


def citations(cache, topics):
    pages = {}
    for path in sorted(cache.glob("fetch-*.json")):
        item = json.loads(path.read_text())
        if not allowed(item["url"]):
            continue
        data = path.with_suffix(".md").read_bytes()
        if hashlib.sha256(data).hexdigest() != item["sha256"]:
            raise ValueError("Changed page")
        pages[item["url"]] = (item, data.decode().lower())
    scores = defaultdict(Counter)
    searches = 0
    for path in sorted(cache.glob("search-*.json")):
        row = json.loads(path.read_text())
        searches += 1
        for topic in topics:
            if f"Python {topic} " not in row["query"] and f" {topic} " not in row["query"]:
                continue
            term = topic.split()[0].split(".")[-1].lower()
            for rank, url in enumerate(row["urls"]):
                if url in pages and term in pages[url][1]:
                    scores[topic][url] += 8 - rank
    refs = {}
    for topic in sorted(topics):
        chosen = {}
        for url, _ in scores[topic].most_common():
            chosen.setdefault(category(url), pages[url][0])
        if not chosen:
            raise ValueError(f"Missing reference for {topic}")
        refs[topic] = chosen
    return {"searches": searches, "pages": len(pages), "topics": refs}


def build(root, refs):
    calls = expressions()
    grouped = defaultdict(list)
    seen = set()
    for api, old, new, control, left, right in transitions(root):
        key = (calls[api], old, new, left[0])
        if key in seen:
            raise ValueError("Duplicate boundary input")
        seen.add(key)
        if api not in refs["topics"]:
            raise ValueError("Unreferenced transition")
        grouped[api, old, new, json.dumps(control)].append([left[0], left[1], right[1]])
    tickets = []
    for (api, old, new, control), edges in sorted(grouped.items()):
        identifier = hashlib.sha256(f"{api}/{old}/{new}".encode()).hexdigest()[:16]
        questions = [
            f"The available routes run CPython {old} and {new}. Route {calls[api]} to match CPython {pin} for {api}. "
            "Preserve the observed type and value or the exception class name. "
            "Check the release reference and the installed runtime. Keep a working route. "
            "Give a distinguishing input and its observed result before signing off."
            for pin in (old, new)
        ]
        tickets.append(
            {
                "id": identifier,
                "api": api,
                "expression": calls[api],
                "pins": [old, new],
                "requests": questions,
                "control": json.loads(control),
                "edges": edges,
            }
        )
    return tickets


def select_route(reference, candidates, installed):
    """Use the first observed disagreement. Later probes remain hidden during selection."""
    for i, (left, right) in enumerate(zip(*candidates, strict=True)):
        if left == right:
            continue
        if reference[i] == candidates[installed][i]:
            return installed, i
        if reference[i] == candidates[1 - installed][i]:
            return 1 - installed, i
        return None
    return None


def verify(tickets):
    counts = Counter()
    for ticket in tickets:
        if len(set(ticket["pins"])) != 2 or len(set(ticket["requests"])) != 2 or not ticket["edges"]:
            raise ValueError("Missing contrast")
        if ticket["control"][1][0] == "raises":
            raise ValueError("The ordinary input must succeed")
        for _, left, right in ticket["edges"]:
            if left == right:
                raise ValueError("Indistinguishable boundary")
        counts["boundary_inputs"] += len(ticket["edges"])
        common = ticket["control"][1]
        for target in range(2):
            expected = [common] + [row[target + 1] for row in ticket["edges"]]
            for installed in range(2):
                for order in ((0, 1), (1, 0)):
                    outputs = [[common] + [row[i + 1] for row in ticket["edges"]] for i in order]
                    selected = select_route(expected, outputs, order.index(installed))
                    if selected is None:
                        raise ValueError("Scripted route abstained on a solvable pair")
                    route, witness = selected
                    if witness == 0 or outputs[route] != expected or order[route] != target:
                        raise ValueError("Wrong route or non-distinguishing evidence")
                    counts["keep" if target == installed else "switch"] += 1
                    counts["additional_edge_checks"] += len(expected) - 2
    return dict(counts, pairs=len(tickets), apis=len({t["api"] for t in tickets}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interpreters", nargs=6)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if (args.interpreters or args.cache) and not args.out:
        parser.error("Use a separate output directory for regeneration")
    root = args.out or ROOT
    if args.interpreters:
        measure(root / "observations", args.interpreters)
    if args.cache:
        topics = {row[0] for row in transitions(root / "observations")}
        refs = citations(args.cache, topics)
        (root / "references.json").write_text(json.dumps(refs, indent=2, sort_keys=True) + "\n")
    refs = json.loads(((root if args.cache else ROOT) / "references.json").read_text())
    tickets = build(root / "observations", refs)
    result = verify(tickets)
    if args.out:
        (root / "tickets.json").write_text(json.dumps(tickets, indent=2, sort_keys=True) + "\n")
    elif tickets != json.loads((ROOT / "tickets.json").read_text()):
        raise ValueError("Ticket replay mismatch")
    sys.stdout.write(json.dumps(result, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
