"""Collect references only. No retrieved text or code enters the executable fixtures."""

import argparse
import hashlib
import json
import sys
import threading
import time
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

from ..sources.mine import request

ROOT = Path(__file__).parent
ANGLES = (
    "site:docs.python.org library reference signature examples edge cases changed in version",
    "site:docs.python.org whatsnew changelog backward incompatible behavior version",
    "site:github.com/python/cpython/issues regression unexpected result version reproducer",
    "site:github.com/python/cpython/pull fix tests compatibility backport",
    "site:github.com/python/cpython Lib test boundary input expected exception",
    "site:docs.python.org migration removed deprecated parameter replacement example",
)


def allowed(url):
    parts = urlsplit(url)
    if parts.netloc != parts.hostname or any(
        k not in {"plain", "highlight"} for k, _ in parse_qsl(parts.query, keep_blank_values=True)
    ):
        return False
    return parts.scheme == "https" and (
        parts.hostname in {"docs.python.org", "peps.python.org"}
        or (parts.hostname == "github.com" and parts.path.startswith("/python/cpython/"))
    )


def identity(text):
    return hashlib.sha256(text.encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("key", type=Path)
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--stop", type=int, required=True)
    parser.add_argument("--fetch", type=int, default=0)
    parser.add_argument("--workers", type=int, default=10)
    parser.add_argument("--queries", type=Path)
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    queries = [f"Python {api} {angle}" for angle in ANGLES for api in (ROOT / "topics.txt").read_text().splitlines()]
    if args.queries:
        queries = args.queries.read_text().splitlines()
    if len(queries) != len(set(queries)):
        raise ValueError("Duplicate search")
    lock = threading.Lock()
    next_request = 0.0

    def collect(item):
        nonlocal next_request
        kind, value = item
        path = args.cache / (kind + "-" + identity(value) + ".json")
        if path.exists():
            return
        body = (
            {"q": value, "depth": "deep", "outputType": "searchResults", "maxResults": 8}
            if kind == "search"
            else {"url": value, "renderJs": False}
        )
        try:
            for attempt in range(6):
                with lock:
                    delay = next_request - time.monotonic()
                    if delay > 0:
                        time.sleep(delay)
                    next_request = time.monotonic() + 0.25
                    with (args.cache / "attempts.jsonl").open("a") as log:
                        log.write(json.dumps([kind, identity(value)]) + "\n")
                try:
                    data = request(kind, body, args.key)
                    break
                except urllib.error.HTTPError as exc:
                    if exc.code != 429 or attempt == 5:
                        raise
                    time.sleep(5 * (attempt + 1))
            if kind == "search":
                urls = [r["url"].split("#")[0] for r in data["results"] if allowed(r["url"])]
                record = {"query": value, "urls": list(dict.fromkeys(urls))}
            else:
                text = data["markdown"]
                if not text.strip():
                    raise ValueError("Empty page")
                record = {"url": value, "sha256": identity(text), "length": len(text)}
                path.with_suffix(".md").write_text(text)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(record))
            tmp.replace(path)
        except Exception as error:
            sys.stderr.write(f"{kind} {getattr(error, 'code', type(error).__name__)} {identity(value)[:10]}\n")

    with ThreadPoolExecutor(args.workers) as pool:
        list(pool.map(collect, (("search", q) for q in queries[args.start : args.stop])))
        urls = {}
        for path in sorted(args.cache.glob("search-*.json")):
            for rank, url in enumerate(json.loads(path.read_text())["urls"]):
                urls[url] = min(rank, urls.get(url, rank))
        ranked = sorted(urls, key=lambda u: (urls[u], u))
        list(pool.map(collect, (("fetch", u) for u in ranked[: args.fetch])))


if __name__ == "__main__":
    main()
