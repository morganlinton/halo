"""Keep only the user-facing reply and aggregate generation metadata."""

import json
import sys
from pathlib import Path

START = "<|start|>assistant"
USER = " to=user<|message|>"


def visible(text, direct):
    full = START + (USER if direct else "") + text
    private = START + " to=self<|message|>" in full
    final = full.split(START)[-1]
    found = final.startswith(USER)
    reply = final[len(USER) :].split("<|")[0] if found else ""
    return reply, private, found


def main(source, out, adapter, limit, direct_only=False):
    import torch  # noqa: PLC0415
    from peft import PeftModel  # noqa: PLC0415
    from transformers import AutoModelForImageTextToText, AutoTokenizer, GenerationConfig  # noqa: PLC0415

    from .....muse.predict import MODEL, REVISION, TEMPLATE  # noqa: PLC0415

    torch.manual_seed(41)
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, padding_side="left")
    tok.chat_template = TEMPLATE.read_text()
    model = AutoModelForImageTextToText.from_pretrained(
        MODEL, revision=REVISION, dtype=torch.bfloat16, device_map={"": "cuda:0"}, attn_implementation="sdpa"
    )
    if adapter:
        model = PeftModel.from_pretrained(model, adapter)
    model.eval()
    eos = model.generation_config.eos_token_id
    stops = set(eos if isinstance(eos, list) else [eos])
    config = GenerationConfig(
        do_sample=False,
        num_beams=1,
        max_new_tokens=limit,
        use_cache=True,
        eos_token_id=eos,
        pad_token_id=tok.pad_token_id,
    )
    rows = [json.loads(s) for s in Path(source).read_text().splitlines()]
    with Path(out).open("x") as f, torch.inference_mode():
        modes = ("direct",) if direct_only else (("free",) if limit == 8192 else ("free", "direct"))
        for mode in modes:
            for i in range(0, len(rows), 4):
                batch = rows[i : i + 4]
                prompts = [
                    tok.apply_chat_template(r["messages"], tokenize=False, add_generation_prompt=True)
                    + (USER if mode == "direct" else "")
                    for r in batch
                ]
                inputs = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
                result = model.generate(**inputs, generation_config=config)
                for row, ids in zip(batch, result[:, inputs.input_ids.shape[1] :].tolist(), strict=True):
                    stop = next((j for j, v in enumerate(ids) if v in stops), len(ids))
                    reply, private, found = visible(
                        tok.decode(ids[:stop], skip_special_tokens=False), mode == "direct"
                    )
                    record = {
                        "id": mode + "/" + row["id"],
                        "output": reply,
                        "internal_turn": private,
                        "found": found,
                        "tokens": min(stop + 1, len(ids)),
                        "capped": stop == limit,
                    }
                    f.write(json.dumps(record) + "\n")
                    f.flush()
                sys.stdout.write(f"{mode} {i + len(batch)}/{len(rows)}\n")
                sys.stdout.flush()


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[4] if len(sys.argv) > 4 else None, int(sys.argv[3]))
