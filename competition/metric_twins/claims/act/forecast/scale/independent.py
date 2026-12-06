"""Exploratory external review of frozen first predictions. Only synthetic initial messages leave the process."""

import argparse
import hashlib
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .fresh import Guided, sessions
from .review import parse
from .world import ROOT, normalize
from .world import sessions as original_sessions

MODEL = "deepseek-ai/DeepSeek-V4.1-Flash-1017-fast"


def prompts(large=False):
    states = original_sessions("final") if large else sessions()
    result = {k: Guided(e).messages() for k, e in states.items() if k.endswith("/00")}
    for k, e in states.items():
        if Guided(e).messages() != result[k.rsplit("/", 1)[0] + "/00"]:
            raise ValueError("Installation changes initial prompt")
    return result


def digest(messages):
    return hashlib.sha256(json.dumps(messages, sort_keys=True).encode()).hexdigest()


def collect(out, key, large, retry_missing=False):
    out.mkdir(parents=True, exist_ok=True)

    lock = threading.Lock()
    retries = 0

    previous = load(ROOT / "independent_results", True) if retry_missing else {}

    def predict(item):
        nonlocal retries
        name, messages = item
        if previous.get(name):
            return
        path = out / (name.replace("/", "_") + ".json")
        if path.exists():
            return
        payload = {
            "model": MODEL,
            "messages": messages,
            "temperature": 0,
            "max_tokens": 4096 if retry_missing else 1280 if large else 2048,
        }
        request = urllib.request.Request(
            "https://api.tokenfactory.nebius.com/v1/chat/completions",
            data=json.dumps(payload).encode(),
            headers={"Authorization": "Bearer " + key.read_text().strip(), "Content-Type": "application/json"},
        )
        for attempt in range(4):
            try:
                with urllib.request.urlopen(request, timeout=180) as response:
                    result = json.load(response)
                break
            except urllib.error.HTTPError as exc:
                with lock:
                    if exc.code not in (429, 502, 503, 529) or attempt == 3 or retries >= 45:
                        raise
                    retries += 1
                time.sleep(2 ** (attempt + 1))
        choice = result["choices"][0]
        action = normalize(choice["message"].get("content") or "")
        expression = action[5:] if action.startswith("PLAN ") else ""
        valid = parse([expression, "x", "x", True])
        usage = result["usage"]
        row = {
            "id": name,
            "prompt": digest(messages),
            "model": result["model"],
            "finish": choice["finish_reason"],
            "prediction": expression if valid else None,
            "inputs": usage["prompt_tokens"],
            "outputs": usage["completion_tokens"],
            "cached": (usage.get("prompt_tokens_details") or {}).get("cached_tokens", 0),
        }
        path.write_text(json.dumps(row) + "\n")

    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(predict, prompts(large).items()))


def load(root, large=False):
    rows = json.loads((root / "independent.json").read_text())
    expected = prompts(large)
    return validate(rows, expected)


def validate(rows, expected):
    if len(rows) != len(expected) or {r["id"]: r["prompt"] for r in rows} != {
        k: digest(v) for k, v in expected.items()
    }:
        raise ValueError("External prompt coverage mismatch")
    for row in rows:
        expr = row["prediction"]
        if row["model"] != MODEL or (expr is not None and not parse([expr, "x", "x", True])):
            raise ValueError("Invalid archived external prediction")
    return {r["id"]: r["prediction"] for r in rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", type=Path)
    parser.add_argument("--key-file", type=Path)
    parser.add_argument("--large", action="store_true")
    parser.add_argument("--retry-missing", action="store_true")
    args = parser.parse_args()
    if args.retry_missing and not (args.collect and args.large):
        parser.error("Use --retry-missing with --large and --collect")
    if args.collect:
        if not args.key_file:
            parser.error("Supply a local credential file")
        collect(args.collect, args.key_file, args.large, args.retry_missing)
        rows = [json.loads(p.read_text()) for p in sorted(args.collect.glob("*.json"))]
        sys.stdout.write(json.dumps(rows, indent=2, sort_keys=True) + "\n")
    else:
        load(ROOT / ("independent_results" if args.large else "fresh_results"), args.large)
