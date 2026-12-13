"""Run a closed loop with actual test feedback. Replay requires only saved actions."""

import argparse
import json
import sys
from pathlib import Path

from .tasks import cases
from .work import LIMIT, Session


def sessions():
    return {key: Session(rules, start) for key, rules, start in cases()}


def report(states):
    result = {}
    for variant, name in enumerate(("broken", "partial", "already_correct", "all")):
        rows = [s.score() for k, s in states.items() if variant == 3 or k.endswith("-" + str(variant))]
        result[name] = {"tasks": len(rows), **{key: sum(r[key] for r in rows) for key in rows[0] if key != "errors"}}
    return result


def replay(path):
    states = sessions()
    for line in path.read_text().splitlines():
        row = json.loads(line)
        s = states[row["id"]]
        s.step(row["action"])
        if s.history[-1][1] != row["feedback"]:
            raise ValueError("Feedback mismatch")
    if any(not s.done and len(s.history) != LIMIT for s in states.values()):
        raise ValueError("Incomplete rollout")
    return states


def load_base(seed=41):
    import torch  # noqa: PLC0415
    from transformers import AutoModelForImageTextToText, AutoTokenizer  # noqa: PLC0415

    from ...muse.predict import MODEL, REVISION, TEMPLATE  # noqa: PLC0415

    torch.manual_seed(seed)
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, padding_side="left")
    tok.chat_template = TEMPLATE.read_text()
    model = AutoModelForImageTextToText.from_pretrained(
        MODEL, revision=REVISION, dtype=torch.bfloat16, device_map={"": "cuda:0"}, attn_implementation="sdpa"
    )
    return tok, model


def policy(adapter):
    return decoder(*load_base(), adapter)


def decoder(tok, model, adapter):
    import torch  # noqa: PLC0415
    from peft import PeftModel  # noqa: PLC0415
    from transformers import GenerationConfig  # noqa: PLC0415

    from ...effort.audit.prompt_check.channel.predict import USER, visible  # noqa: PLC0415

    if adapter:
        model = PeftModel.from_pretrained(model, adapter)
    model.eval()
    eos = model.generation_config.eos_token_id
    stops = set(eos if isinstance(eos, list) else [eos])
    config = GenerationConfig(
        do_sample=False,
        num_beams=1,
        max_new_tokens=48,
        use_cache=True,
        eos_token_id=eos,
        pad_token_id=tok.pad_token_id,
    )

    @torch.inference_mode()
    def choose(batch):
        prompts = [
            tok.apply_chat_template(s.messages(), tokenize=False, add_generation_prompt=True) + USER for s in batch
        ]
        inputs = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
        outputs = model.generate(**inputs, generation_config=config)
        for ids in outputs[:, inputs.input_ids.shape[1] :].tolist():
            end = next((i for i, v in enumerate(ids) if v in stops), len(ids))
            reply, private, found = visible(tok.decode(ids[:end], skip_special_tokens=False), True)
            yield (reply.strip() if found and not private and end < len(ids) else "INVALID"), min(end + 1, len(ids))

    return choose


def rollout(path, choose, *, states=None, batch_size=6):
    states = sessions() if states is None else states
    with path.open("x") as f:
        for _ in range(LIMIT):
            active = [k for k, s in states.items() if not s.done]
            for i in range(0, len(active), batch_size):
                keys = active[i : i + batch_size]
                for k, (action, tokens) in zip(keys, choose([states[k] for k in keys]), strict=True):
                    s = states[k]
                    s.step(action)
                    f.write(
                        json.dumps({"id": k, "action": action, "tokens": tokens, "feedback": s.history[-1][1]}) + "\n"
                    )
                    f.flush()
    return states


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--generate", action="store_true")
    parser.add_argument("--adapter")
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    if args.adapter and not args.generate:
        parser.error("Use --generate with --adapter")
    states = rollout(args.path, policy(args.adapter)) if args.generate else replay(args.path)
    if args.save:
        for key, s in states.items():
            s.save(args.save / key)
    sys.stdout.write(json.dumps(report(states), indent=2) + "\n")
