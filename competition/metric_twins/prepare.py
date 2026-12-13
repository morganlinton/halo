"""Render three launchable Halo recipes and audit training-token exposure before spending compute."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import yaml
from transformers import AutoTokenizer

from .questions import MODEL, REVISION

RECIPE = Path(__file__).resolve().parents[2] / "examples/sft/qwen3/qwen3-4b-ultrachat-lora.yaml"


def budget(path, tokenizer):
    totals = Counter()
    turns = Counter()
    longest = 0
    for line in path.read_text().splitlines():
        chat = json.loads(line)["messages"]
        ids = tokenizer.apply_chat_template(chat, tokenize=True, return_dict=False, add_generation_prompt=False)
        totals["rows"] += 1
        totals["rendered_tokens"] += len(ids)
        longest = max(longest, len(ids))
        for prompt, answer in zip(chat[::2], chat[1::2], strict=True):
            turns[(prompt["content"], answer["content"])] += 1
            totals["answer_text_tokens"] += len(tokenizer.encode(answer["content"], add_special_tokens=False))
    return dict(totals, longest=longest), turns


def prepare(corpus, out, snapshot=None, gradient_accumulation_steps=4):
    if gradient_accumulation_steps < 1:
        raise ValueError("gradient_accumulation_steps must be positive")
    tokenizer = AutoTokenizer.from_pretrained(snapshot or MODEL, revision=REVISION)
    stats, turns = {}, {}
    for arm in ("vanilla", "paired"):
        stats[arm], turns[arm] = budget(corpus / (arm + ".jsonl"), tokenizer)
    if turns["vanilla"] != turns["paired"]:
        raise ValueError("Training arms differ in prompt or answer exposure")
    if max(x["longest"] for x in stats.values()) > 1024:
        raise ValueError("A training example exceeds the context budget")
    if abs(stats["paired"]["rendered_tokens"] / stats["vanilla"]["rendered_tokens"] - 1) > 0.02:
        raise ValueError("Training arms differ by more than 2% in rendered tokens")
    out.mkdir(parents=True, exist_ok=True)
    for arm in ("vanilla", "paired", "smoke"):
        cfg = yaml.safe_load(RECIPE.read_text())
        cfg.pop("test_size")
        cfg.pop("eval_steps")
        cfg.update(
            model_revision=REVISION,
            dataset=[str(corpus / ("vanilla.jsonl" if arm == "vanilla" else "paired.jsonl"))],
            per_device_train_batch_size=1,
            per_device_eval_batch_size=1,
            gradient_accumulation_steps=gradient_accumulation_steps,
            warmup_steps=1,
            max_length=1024,
            eval_strategy="no",
            save_strategy="epoch",
            report_to="none",
            push_to_hub=False,
            train_on_completions_only=True,
            train_on_last_assistant_only=False,
            seed=41,
            data_seed=41,
            output_dir=str(out / (arm + "-checkpoints")),
            dataloader_num_workers=0,
        )
        if arm == "smoke":
            cfg.update(max_steps=2, gradient_accumulation_steps=1, save_strategy="steps", save_steps=2)
        (out / (arm + ".yaml")).write_text(yaml.safe_dump(cfg, sort_keys=False))
    sys.stdout.write(json.dumps(stats, indent=2) + "\n")
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("corpus", type=Path)
    parser.add_argument("config_dir", type=Path)
    parser.add_argument("--snapshot")
    parser.add_argument("--gradient-accumulation-steps", type=int, default=4)
    args = parser.parse_args()
    prepare(args.corpus.resolve(), args.config_dir.resolve(), args.snapshot, args.gradient_accumulation_steps)
