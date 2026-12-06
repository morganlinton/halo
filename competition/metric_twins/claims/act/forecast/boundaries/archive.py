"""Preserve public source provenance without page bodies or provider credentials."""

import argparse
import gzip
import json
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

from .catalog import category
from .mine import ROOT, allowed


def export(cache, destination):
    searches = []
    pages = {}
    for path in sorted(cache.glob("search-*.json")):
        row = json.loads(path.read_text())
        searches.append({"query": row["query"], "urls": [u for u in row["urls"] if allowed(u)]})
    for path in sorted(cache.glob("fetch-*.json")):
        page = json.loads(path.read_text())
        if not allowed(page["url"]):
            continue
        pages[page["url"]] = {"sha256": page["sha256"], "length": page["length"]}
    urls = {u for row in searches for u in row["urls"]}
    if not pages.keys() <= urls or any(not allowed(u) or urlsplit(u).username for u in urls):
        raise ValueError("Unexpected URL in source archive")
    data = json.dumps({"searches": searches, "pages": pages}, sort_keys=True).encode()
    destination.write_bytes(gzip.compress(data, mtime=0))


def verify(path):
    data = json.loads(gzip.decompress(path.read_bytes()))
    refs = json.loads(path.with_name("references.json").read_text())
    if len(data["searches"]) != refs["searches"] or len(data["pages"]) != refs["pages"]:
        raise ValueError("Incomplete source archive")
    for topic in refs["topics"].values():
        for page in topic.values():
            if data["pages"][page["url"]]["sha256"] != page["sha256"]:
                raise ValueError("Reference digest mismatch")
    return {
        "searches": len(data["searches"]),
        "pages": len(data["pages"]),
        "categories": Counter(map(category, data["pages"])),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT)
    args = parser.parse_args()
    archive = args.out / "links.json.gz"
    if args.cache:
        export(args.cache, archive)
    sys.stdout.write(json.dumps(verify(archive), sort_keys=True) + "\n")
