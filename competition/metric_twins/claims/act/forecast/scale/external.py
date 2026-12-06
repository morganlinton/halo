"""Collect independent one-shot repairs on development tickets. Never execute teacher code."""

import argparse
import concurrent.futures
import json
import sys
from pathlib import Path

from ..sources.generate import MODELS, request
from .world import sessions


def prompt(e):
    t = e.ticket
    return f"""Repair two Python wrappers for arbitrary strings. {t.text}
Each wrapper runs a hidden helper and returns x, its helper's output. A helper either already implements the requirement, passes input through, or inserts one to three tildes immediately before each occurrence of one fixed character. Helpers are independent. Original checks pass on empty input and 'neutral'. Preserve working wrappers and all unrelated characters, including any pre-existing tildes.
Probe input {t.probe()!r}. Current outputs in order {e.actual(t.probe())!r}.
Return a JSON array [prediction,first,second,finished]. Prediction is the desired operation on raw input x. First and second are the proposed final return expressions on the respective helper outputs x. Each expression must be a JSON string starting with x and may chain up to four Python replace, removeprefix or removesuffix calls with literal strings, at most 140 characters. Leave working expressions as x. Finished is a JSON boolean: true if you would sign off on correctness for arbitrary inputs, false if uncertain. Return only the array."""


def collect(folder, key, model_index, case, e, limit):
    path = folder / (case.replace("/", "-") + f"-{model_index}.json")
    if path.exists():
        return
    try:
        result = request(MODELS[model_index], prompt(e), limit, key)
    except (OSError, ValueError) as exc:
        sys.stderr.write(f"{path.name} {type(exc).__name__} {getattr(exc, 'code', '')}\n")
        return
    result.update(case=case, limit=limit)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(result, sort_keys=True))
    tmp.replace(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("key", type=Path)
    parser.add_argument("install", choices=("00", "01", "10", "11"))
    parser.add_argument("direction", choices=("0", "1"))
    parser.add_argument("--limit", type=int, default=4096)
    parser.add_argument("--workers", type=int, default=16)
    parser.add_argument("--pairs", type=int, default=48)
    parser.add_argument("--start", type=int, default=0)
    args = parser.parse_args()
    states = sessions("dev")
    keys = sorted(k for k in states if k.endswith("/" + args.direction + "/" + args.install))[
        args.start : args.start + args.pairs
    ]
    args.out.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        tasks = [
            pool.submit(collect, args.out, args.key, i, k, states[k], args.limit)
            for k in keys
            for i in range(len(MODELS))
        ]
        for task in concurrent.futures.as_completed(tasks):
            task.result()
