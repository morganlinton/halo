"""Run base Glimmer and a LoRA adapter on a spending quiz, with an optional ARC-Easy check."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pyarrow.parquet as pq
from huggingface_hub import hf_hub_download

from ..evaluate import score
from ..generate import dump_rows
from ..questions import messages
from ..spending import fingerprint
from ..wording_pilot.quiz import HERE, sha
from ..wording_pilot.quiz_data import generate_quiz

ARC_REVISION = "210d026faf9955653af8916fad021475a3f00453"


def science_questions():
    path = hf_hub_download(
        "allenai/ai2_arc", "ARC-Easy/validation-00000-of-00001.parquet", repo_type="dataset", revision=ARC_REVISION
    )
    rows = pq.read_table(path).to_pylist()
    sample = sorted(rows, key=lambda row: hashlib.sha256(row["id"].encode()).digest())[:32]
    prompts, answers = [], {}
    for row in sample:
        choices = row["choices"]
        options = "\n".join(f"{k}. {v}" for k, v in zip(choices["label"], choices["text"], strict=True))
        key = "arc-" + row["id"]
        text = f"{row['question']}\n{options}\nReply with only the label of the correct choice."
        prompts.append({"id": key, "messages": [{"role": "user", "content": text}]})
        answers[key] = row["answerKey"]
    return prompts, answers


def evaluate(output, adapter, with_arc, fresh_seed, inference_seed):
    output.mkdir(parents=True, exist_ok=False)
    root = output / "quiz"
    tasks = generate_quiz(root, fresh_seed=fresh_seed)
    seal = json.loads((HERE / "seal.json").read_text())
    prompts = [{"id": t["id"], "messages": messages(t)} for t in tasks]
    prompt_path = output / "prompts.jsonl"
    dump_rows(prompt_path, prompts)
    cohort = {"test": fingerprint(root, "test"), "prompts": sha(prompt_path)}
    if fresh_seed is None and any(cohort[key] != seal[key] for key in cohort):
        raise ValueError("Quiz or inference prompts differ from the frozen experiment")
    cohort.update(fresh_seed=fresh_seed, inference_seed=inference_seed, sql_questions=len(tasks))
    (output / "cohort.json").write_text(json.dumps(cohort, indent=2) + "\n")
    answers = {}
    if with_arc:
        extra, answers = science_questions()
        prompts.extend(extra)
        dump_rows(prompt_path, prompts)
    for arm in ("base", "adapter"):
        cmd = [
            sys.executable,
            "-m",
            "competition.glimmer_repair.muse.predict",
            str(prompt_path),
            str(output / f"{arm}.jsonl"),
            "--seed",
            str(inference_seed),
        ]
        if arm == "adapter":
            cmd.extend(["--adapter", adapter])
        subprocess.run(cmd, check=True)
    for arm in ("base", "adapter"):
        rows = [json.loads(line) for line in (output / f"{arm}.jsonl").read_text().splitlines()]
        if [r["id"] for r in rows] != [r["id"] for r in prompts]:
            raise ValueError(f"Incomplete or reordered predictions for {arm}")
        predictions = {r["id"]: r["output"] for r in rows}
        report = score(root, tasks, {t["id"]: predictions[t["id"]] for t in tasks})
        if with_arc:
            report["arc_easy"] = {
                "correct": sum(predictions[k].strip() == expected for k, expected in answers.items()),
                "total": len(answers),
                "grading": "exact choice label after trimming whitespace",
                "revision": ARC_REVISION,
            }
        (output / f"{arm}-score.json").write_text(json.dumps(report, indent=2) + "\n")
        sys.stdout.write(f"{arm}: {report['summary']}, ARC-Easy: {report.get('arc_easy')}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--adapter", required=True, help="Local PEFT directory or Hugging Face adapter repository")
    parser.add_argument("--with-arc", action="store_true")
    parser.add_argument("--fresh-seed", type=int, help="Generate new receipts, products and dates")
    parser.add_argument("--seed", type=int, default=41, help="Inference seed for both models")
    args = parser.parse_args()
    evaluate(args.output, args.adapter, args.with_arc, args.fresh_seed, args.seed)
