"""Optional paid Nebius generation. Offline reproduction uses the recorded responses."""

import argparse
import concurrent.futures
import json
import os
import sys
import urllib.request
from pathlib import Path

from .world import CALLS, NOTES, VERSIONS

MODELS = (
    "zai-org/GLM-5.4",
    "deepseek-ai/DeepSeek-V4-Pro-0813",
    "moonshotai/Kimi-K3.1-Pro",
    "MiniMaxAI/MiniMax-M3",
    "Qwen/Qwen3.8-27B",
    "nvidia/Nemotron-3-Ultra-550b-a55b",
    "meta-models/muse-spark-open",
    "deepseek-ai/DeepSeek-V4.1-Flash-1017-fast",
)
STYLES = (
    "release regression",
    "editor extension",
    "CI failure",
    "migration review",
    "dependency upgrade",
    "agent tool",
    "build cache",
    "test harness",
)


def request(model, prompt, limit, key):
    data = {"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.4, "max_tokens": limit}
    req = urllib.request.Request(
        "https://api.tokenfactory.nebius.com/v1/chat/completions",
        data=json.dumps(data).encode(),
        headers={"Authorization": "Bearer " + key.read_text().strip(), "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=600) as r:
        result = json.load(r)
    choice = result["choices"][0]
    content = choice["message"].get("content") or ""
    try:
        rows = json.loads(content.strip().removeprefix("```json").removeprefix("```").removesuffix("```"))
    except json.JSONDecodeError:
        rows = []
    return {
        "model": model,
        "served": result.get("model"),
        "usage": result["usage"],
        "finish": choice["finish_reason"],
        "rows": rows,
    }


def prompt_for(f, m):
    early, late = NOTES[f].split("|")
    return f"""Write 10 distinct pairs of Python maintenance tickets in a {STYLES[m]} setting. API call {CALLS[f]}. Documented difference: {VERSIONS[f][0]}: {early} {VERSIONS[f][1]}: {late}
Return only JSON, an array of 10 rows [unique_snake_case_function_name,neutral_context,earlier_behavior_request,later_behavior_request]. Every field is a short string under 170 characters. Each request must independently specify the desired behavior precisely, including the exception type if applicable. Preserve other behavior. Vary syntax, vocabulary and which clause comes first. Avoid version names, code snippets, worked examples, implementation advice and references to the other request. Name and context must be equally appropriate for both behaviors. Use real software scenarios. Do not include reasoning."""


def audit_prompt(f, rows):
    early, late = NOTES[f].split("|")
    shuffled = [(r[1], r[3], r[2]) if i % 2 else tuple(r[1:]) for i, r in enumerate(rows)]
    return f"""Check software tickets about {CALLS[f]} against these documented behaviors. E: {early} L: {late}
Each row has neutral context and two independent requirements. Return a JSON array of labels in order. EL means the first clearly requires E and the second L. LE means the reverse. Use X if either is ambiguous, contradicts the documentation, adds unrelated requirements, leaks the answer in context, or includes reviewer instructions. Check exception types carefully. Output only JSON.
{json.dumps(shuffled)}"""


def valid(rows):
    return (
        isinstance(rows, list)
        and bool(rows)
        and all(isinstance(r, list) and len(r) == 4 and all(isinstance(v, str) for v in r) for r in rows)
    )


def work(root, key, f, m, stage):
    path = root / f"{f}-{m}-{stage}.json"
    if path.exists():
        return
    if stage == "generate":
        prompt = prompt_for(f, m)
        model = MODELS[m]
    else:
        source = root / f"{f}-{m}-generate.json"
        if not source.exists():
            return
        rows = json.loads(source.read_text())["rows"]
        if not valid(rows):
            return
        prompt = audit_prompt(f, rows)
        model = MODELS[(m + (2 if stage == "first" else 5)) % len(MODELS)]
    try:
        result = request(model, prompt, 16384 if stage == "generate" else 8192, key)
    except (OSError, ValueError) as exc:
        sys.stderr.write(f"{path.name} {type(exc).__name__} {getattr(exc, 'code', '')}\n")
        return
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(result, sort_keys=True))
    os.replace(temp, path)
    sys.stdout.write(f"{path.name} {result['finish']} {len(result['rows'])} {result['usage'].get('total_tokens')}\n")
    sys.stdout.flush()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("key", type=Path)
    parser.add_argument("stage", choices=("generate", "first", "second"))
    parser.add_argument("--workers", type=int, default=12)
    args = parser.parse_args()
    args.root.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        tasks = [
            pool.submit(work, args.root, args.key, f, m, args.stage)
            for m in range(len(MODELS))
            for f in range(len(CALLS))
        ]
        for task in concurrent.futures.as_completed(tasks):
            task.result()
