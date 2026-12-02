"""Generate SQL from prompt-only JSONL in the pinned Glimmer image."""

import argparse
import json
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForImageTextToText, AutoTokenizer, GenerationConfig

MODEL = "meta-models/Muse-Glimmer-30B"
REVISION = "1297fd7dfeac4598948a5d15886968435c81c2b7"
TEMPLATE = Path("jinja-templates/muse-glimmer/muse-glimmer-reasoning-effort.jinja")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("prompts", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--adapter")
    parser.add_argument("--seed", type=int, default=41)
    args = parser.parse_args()
    torch.manual_seed(args.seed)
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, padding_side="left")
    tokenizer.chat_template = TEMPLATE.read_text()
    model = AutoModelForImageTextToText.from_pretrained(
        MODEL,
        revision=REVISION,
        dtype=torch.bfloat16,
        device_map={"": "cuda:0"},
        attn_implementation="sdpa",
    )
    if args.adapter:
        model = PeftModel.from_pretrained(model, args.adapter)
    model.eval()
    settings = GenerationConfig(
        do_sample=False,
        num_beams=1,
        max_new_tokens=256,
        use_cache=True,
        eos_token_id=model.generation_config.eos_token_id,
        pad_token_id=tokenizer.pad_token_id,
    )
    rows = [json.loads(line) for line in args.prompts.read_text().splitlines()]
    with args.output.open("x") as out, torch.inference_mode():
        for i in range(0, len(rows), 4):
            batch = rows[i : i + 4]
            prompts = [
                tokenizer.apply_chat_template(row["messages"], tokenize=False, add_generation_prompt=True)
                + " to=user<|message|>"
                for row in batch
            ]
            inputs = tokenizer(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
            sequences = model.generate(**inputs, generation_config=settings)
            answers = tokenizer.batch_decode(sequences[:, inputs.input_ids.shape[1] :], skip_special_tokens=True)
            for row, answer in zip(batch, answers, strict=True):
                print(json.dumps({"id": row["id"], "output": answer}), file=out, flush=True)


if __name__ == "__main__":
    main()
