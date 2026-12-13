"""Generate fresh PEP 616 requests and classify their direction independently."""

import argparse
import concurrent.futures
import json
from pathlib import Path

from ..sources.generate import MODELS, request, valid

GOALS = (
    ("remove one exact leading {A}{B} if present", "remove one exact trailing {A}{B} if present"),
    ("remove one exact leading {A}{B} if present", "remove up to two consecutive leading copies of {A}{B}"),
    ("remove one exact trailing {A}{B} if present", "remove up to two consecutive trailing copies of {A}{B}"),
    (
        "replace every {A} with {B}, then remove one leading {B} if present",
        "remove one leading {B} if present, then replace every {A} with {B}",
    ),
)


def generate(out, key, i):
    family = i % 4
    left, right = GOALS[family]
    path = out / f"{i}.json"
    if not path.exists():
        prompt = f"""PEP 616 distinguishes removing an exact affix from stripping a character set. Write 12 original opposite developer ticket pairs about Python string utilities. Both functions must {left} in the left request. Both must {right} in the right request. Otherwise preserve all characters. Use literal placeholders {{A}} and {{B}} exactly as shown. No code or examples. Vary the software setting and natural wording. Return only a JSON array of [unique_snake_case_tool,second_snake_case_tool,standalone_left_request,standalone_right_request] rows. Keep each request under 200 characters."""
        result = request(MODELS[i % 8], prompt, 16384, key)
        path.write_text(json.dumps({"family": family, "prompt": prompt, **result}))
    result = json.loads(path.read_text())
    if "audit" in result or not valid(result["rows"]):
        return
    items = [r[2:] if j % 2 else r[:1:-1] for j, r in enumerate(result["rows"])]
    prompt = f"""Classify each pair against L = {left} and R = {right}. Return a JSON array of strings, one per pair. LR means first request L and second R. RL means reversed. X means ambiguous, incorrect or extra requirements. Check exact multiplicity, ordering and boundaries. No explanation.\n{json.dumps(items)}"""
    result["audit"] = {"prompt": prompt, **request(MODELS[(i + 3) % 8], prompt, 12288, key)}
    path.write_text(json.dumps(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("key", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(12) as pool:
        futures = [pool.submit(generate, args.out, args.key, i) for i in range(16)]
        for future in concurrent.futures.as_completed(futures):
            future.result()
