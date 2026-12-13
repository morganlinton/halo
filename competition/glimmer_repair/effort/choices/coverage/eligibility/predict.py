"""Restrict each independent field judgment to the same two single-token options."""

import json
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForImageTextToText, AutoTokenizer

from competition.glimmer_repair.muse.predict import MODEL, REVISION, TEMPLATE

from .cli import arguments


def predict(labels="NY"):
    args = arguments()
    source, dest, adapter = args.source, args.dest, args.adapter
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, padding_side="left")
    tok.chat_template = TEMPLATE.read_text()
    ids = [tok.encode(x, add_special_tokens=False) for x in labels]
    if any(len(x) != 1 for x in ids) or len({x[0] for x in ids}) != len(ids):
        raise ValueError(ids)
    model = AutoModelForImageTextToText.from_pretrained(
        MODEL, revision=REVISION, dtype=torch.bfloat16, device_map={"": "cuda:0"}, attn_implementation="sdpa"
    )
    if adapter:
        model = PeftModel.from_pretrained(model, adapter)
    model.eval()
    rows = [json.loads(x) for x in Path(source).read_text().splitlines()]
    with Path(dest).open("x") as out, torch.inference_mode():
        for i in range(0, len(rows), 8):
            batch = rows[i : i + 8]
            prompts = [
                tok.apply_chat_template(r["messages"], tokenize=False, add_generation_prompt=True)
                + " to=user<|message|>"
                for r in batch
            ]
            inputs = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
            logits = model.generate(
                **inputs,
                max_new_tokens=1,
                do_sample=False,
                return_dict_in_generate=True,
                output_logits=True,
                pad_token_id=tok.pad_token_id,
            ).logits[0]
            values = logits[:, [x[0] for x in ids]].float().tolist()
            for row, scores in zip(batch, values, strict=True):
                result = (
                    dict(zip(labels, scores, strict=True)) if labels != "NY" else {"no": scores[0], "yes": scores[1]}
                )
                out.write(json.dumps({"id": row["id"], **result}, allow_nan=False) + "\n")


if __name__ == "__main__":
    predict()
