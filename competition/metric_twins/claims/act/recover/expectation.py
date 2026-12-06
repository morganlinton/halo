"""Predict required outputs before revealing the first probe. No reference output enters generation."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

from ..run import decoder, load_base, rollout
from . import check_python, dependency, feedback, score
from .tasks import Spec
from .verify import ROOT, match
from .world import argument

CASES = (
    Spec("topic", "prefix", "topic/", "fix"),
    Spec("check", "suffix", ".test", "login"),
    Spec("key", "prefix", "KEY_", "alpha"),
    Spec("binary", "suffix", ".bin", "core"),
)
MODES = ("plain", "reminder", "predict")
ADVICE = "Compare the required library and CLI outputs for that input with the actual outputs. If either differs, repair the responsible function before finishing."


def sessions():
    return dependency.sessions(CASES, unfinished=True)


class View:
    def __init__(self, turns):
        self.turns = turns

    def messages(self):
        return self.turns


def forecast(s, x):
    request = " ".join(r.goal + "." for r in s.rules.values())
    text = (
        f"Required behavior. {request} For input {x!r}, what should the library and CLI return if implemented correctly? "
        'Return only a JSON array of two strings in that order, such as ["left","right"].'
    )
    return View([s.messages()[0], {"role": "user", "content": text}])


def play(path, mode, choose):
    states = sessions()
    ids = {id(s): k for k, s in states.items()}
    notes = {}
    predictions = {}

    def decide(batch):
        views = []
        for s in batch:
            turns = s.messages()
            if id(s) in notes and mode != "plain":
                turns[-1]["content"] += "\n" + notes[id(s)]
            views.append(View(turns))
        actions = list(choose(views))
        pending = []
        for s, (action, _) in zip(batch, actions, strict=True):
            x = argument(action)
            if x is not None and id(s) not in notes:
                notes[id(s)] = ADVICE
                if mode == "predict":
                    pending.append((s, x))
        if pending:
            responses = choose([forecast(s, x) for s, x in pending])
            for (s, x), (answer, tokens) in zip(pending, responses, strict=True):
                predictions[ids[id(s)]] = {"input": x, "answer": answer, "tokens": tokens}
                notes[id(s)] = f"Your earlier prediction for {x!r} was {answer!r}. " + ADVICE
        return actions

    rollout(path, decide, states=states)
    path.with_suffix(".predictions.json").write_text(json.dumps(predictions, indent=2, sort_keys=True) + "\n")


def report(path):
    result = feedback.report(path, sessions)
    states, _ = score.replay(path, sessions)
    first = {}
    if path.stem.startswith("predict-"):
        for k, s in states.items():
            for action, _ in s.history:
                x = argument(action)
                if x is not None:
                    first[k] = x
                    break
    preds = json.loads(path.with_suffix(".predictions.json").read_text())
    if {k: p["input"] for k, p in preds.items()} != first:
        raise ValueError("Missing or mismatched first probe")
    valid = correct = 0
    for k, p in preds.items():
        try:
            pair = json.loads(p["answer"])
        except ValueError:
            continue
        if isinstance(pair, list) and len(pair) == 2 and all(isinstance(x, str) for x in pair):
            valid += 1
            correct += pair == list(states[k].spec.expected(first[k], True))
    result["totals"].update(
        predictions=len(preds), valid=valid, correct=correct, extra_tokens=sum(p["tokens"] for p in preds.values())
    )
    return result


def generate(out, weights):
    from peft import PeftModel  # noqa: PLC0415

    tok, model = load_base()
    for i, seed in enumerate(feedback.SEEDS):
        name = f"feedback-{seed}"
        with (weights / name / "adapter_model.safetensors").open("rb") as f:
            if (
                hashlib.file_digest(f, "sha256").hexdigest()
                != (ROOT / "feedback" / name / "weights.sha256").read_text().strip()
            ):
                raise ValueError("Unexpected adapter")
        if i:
            model.load_adapter(str(weights / name), adapter_name=name)
        else:
            model = PeftModel.from_pretrained(model, str(weights / name), adapter_name=name)
        model.set_adapter(name)
        choose = decoder(tok, model, None)
        for mode in MODES:
            path = out / f"{mode}-{seed}.jsonl"
            play(path, mode, choose)
            path.with_suffix(".complete").write_text("complete\n")


def verify(record):
    folder = ROOT / "expectation"
    for seed in feedback.SEEDS:
        for mode in MODES:
            path = folder / f"{mode}-{seed}.jsonl"
            result = report(path)
            check = check_python.check(path, True, sessions)
            for dest, value in [(path.with_suffix(".json"), result), (folder / (path.stem + "-python.json"), check)]:
                if record and not dest.exists():
                    dest.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
                match(dest, value)
            sys.stdout.write(f"{path.stem} {result['totals']}\n")
            sys.stdout.flush()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generate", nargs=2, type=Path)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    if args.generate:
        generate(*args.generate)
    else:
        verify(args.record)
