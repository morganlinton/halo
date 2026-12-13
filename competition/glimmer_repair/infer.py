"""Run the same single-turn greedy decoder on base Qwen or a local PEFT adapter."""

import argparse
import json
import sys
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig

from .evaluate import cohort, score
from .questions import MODEL, REVISION, messages


def main():
    p = argparse.ArgumentParser()
    p.add_argument("corpus", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--adapter")
    p.add_argument("--report", type=Path, required=True)
    p.add_argument("--snapshot", help="local mirror of the pinned Hub revision")
    p.add_argument("--device", choices=("cpu", "mps", "cuda"), default="cuda")
    p.add_argument("--seed", type=int, default=41)
    p.add_argument("--split", choices=("probe", "dev", "test"), default="probe")
    args = p.parse_args()
    tasks = cohort(args.corpus, args.split)
    torch.manual_seed(args.seed)
    model_path = args.snapshot or MODEL
    tokenizer = AutoTokenizer.from_pretrained(model_path, revision=REVISION)
    model = AutoModelForCausalLM.from_pretrained(
        model_path, revision=REVISION, dtype=torch.bfloat16, attn_implementation="sdpa"
    ).to(args.device)
    if args.adapter:
        model = PeftModel.from_pretrained(model, args.adapter)
    model.eval()
    config = GenerationConfig(
        do_sample=False,
        num_beams=1,
        max_new_tokens=256,
        use_cache=True,
        eos_token_id=model.generation_config.eos_token_id,
        pad_token_id=tokenizer.pad_token_id,
    )
    predictions = {}
    with args.out.open("x") as stream, torch.inference_mode():
        for task in tasks:
            prompt = tokenizer.apply_chat_template(messages(task), tokenize=False, add_generation_prompt=True)
            batch = tokenizer(prompt, return_tensors="pt", add_special_tokens=False).to(args.device)
            result = model.generate(**batch, generation_config=config)
            answer = tokenizer.decode(result[0, batch.input_ids.shape[1] :], skip_special_tokens=True)
            predictions[task["id"]] = answer
            print(json.dumps({"id": task["id"], "output": answer}), file=stream, flush=True)
            sys.stderr.write(task["id"] + "\n")

    report = score(args.corpus, tasks, predictions)
    report["conditions"] = {
        "model": MODEL,
        "revision": REVISION,
        "adapter": args.adapter,
        "device": args.device,
        "dtype": "bfloat16",
        "attention": "sdpa",
        "max_new_tokens": 256,
        "decoding": "greedy",
        "seed": args.seed,
        "data_seed": int((args.corpus / "seed.txt").read_text()),
        "split": args.split,
        "torch": torch.__version__,
    }
    args.report.write_text(json.dumps(report, indent=2) + "\n")
    sys.stdout.write(json.dumps(report["summary"], indent=2) + "\n")


if __name__ == "__main__":
    main()
