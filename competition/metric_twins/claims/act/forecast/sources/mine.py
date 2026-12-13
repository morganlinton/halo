"""Optional live Linkup refresh. Saved citations and local version notes drive the offline experiment."""

import argparse
import hashlib
import json
import urllib.request
from pathlib import Path

from .world import read


def request(endpoint, body, key):
    req = urllib.request.Request(
        "https://api.linkup.so/v1/" + endpoint,
        data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + key.read_text().strip(), "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=180) as response:
        return json.load(response)


def refresh(out, key):
    out.mkdir(parents=True)
    catalog = read("references")
    searches = [(r["query"], "deep", "sourcedAnswer") for r in catalog["playground_deep"]]
    searches.extend((q, "standard", "searchResults") for q in catalog["direct_standard"])
    searches.extend((r["query"], "deep", "searchResults") for r in catalog["references"] if "query" in r)
    for i, (q, depth, kind) in enumerate(searches):
        body = {"q": q, "depth": depth, "outputType": kind}
        if kind == "searchResults":
            body["maxResults"] = 4 if depth == "standard" else 10
        result = request("search", body, key)
        (out / f"search-{i}.json").write_text(json.dumps(result))
    hashes = {}
    for entry in catalog["references"]:
        for n, ref in enumerate(entry.get("refs", [entry])):
            text = request("fetch", {"url": ref["url"], "renderJs": False}, key)["markdown"]
            path = out / f"page-{entry['id']}-{n}.md"
            path.write_text(text)
            sha = hashlib.sha256(path.read_bytes()).hexdigest()
            hashes[path.name] = {"sha256": sha, "matches_recorded": sha == ref["sha256"]}
    (out / "comparison.json").write_text(json.dumps(hashes, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("key", type=Path)
    args = parser.parse_args()
    refresh(args.out, args.key)
