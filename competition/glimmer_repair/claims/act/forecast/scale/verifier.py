"""Score a model as the second opinion that releases finished work. It sees only each request's first prompt."""

import argparse
import gzip
import json
import sys
from pathlib import Path

from ...run import decoder, load_base
from .retry_review import decide, replay
from .review import plans
from .run import check_adapter, digest, save
from .world import ROOT, SEEDS, sessions

WRITER = 503
VOTERS = tuple(seed for seed in SEEDS if seed != WRITER)
RESULTS = ROOT / "results"
BATCH = 6  # The archive ran 24 installations at a time: six requests, each four times. Same padding here.


def requests(split="final"):
    return {key: state for key, state in sessions(split).items() if key.endswith("/00")}


def predict(path, choose, states, batch_size=BATCH):
    """Write one first-turn action per request. No feedback, patch or grade is available here."""
    keys = list(states)
    lines = []
    for i in range(0, len(keys), batch_size):
        batch = keys[i : i + batch_size]
        for key, (action, tokens) in zip(batch, choose([states[k] for k in batch]), strict=True):
            lines.append(json.dumps({"id": key, "action": action, "tokens": tokens}) + "\n")
    with path.open("xb") as stream:
        stream.write(gzip.compress("".join(lines).encode(), mtime=0))


def spread(path, split="final"):
    """Give all four installations of a request the prediction made from their shared first prompt."""
    first = plans(path)
    states = sessions(split)
    if len(gzip.decompress(path.read_bytes()).splitlines()) != len(first):
        raise ValueError("Duplicate predictions")
    if set(first) != {key for key in states if key.endswith("/00")}:
        raise ValueError("Incomplete predictions")
    return {key: first[key[:-2] + "00"] for key in states}


def score(voters, split="final", keys=None, writer=WRITER):
    """Replay candidate 1 for the selected writer. One agreeing voter releases a finish."""
    guided = plans(RESULTS / "base" / f"guided{split}.jsonl.gz")
    states = replay(RESULTS / f"plan1-{writer}" / f"{split}.jsonl.gz", split)
    if keys is not None:
        states = {k: states[k] for k in keys}
    row = decide(states, guided, voters, minimum_votes=1)["agreement"]
    return {
        "attempts": row["attempts"],
        "correct": row["verified"],
        "wrong": row["wrong"],
        "withheld": row["withheld_or_timeout"],
    }


def archive(split="final"):
    """Score the saved first actions. Needs no model."""
    saved = {name: plans(RESULTS / name / f"{split}.jsonl.gz") for name in ("base", *(f"plan1-{s}" for s in VOTERS))}
    return {"base": score([saved["base"]], split), "trained": score([saved[f"plan1-{s}"] for s in VOTERS], split)}


def controls(writer=WRITER):
    """Hold the writer and retry fixed. Compare one call each, then the two-peer rule."""
    keys = sessions("final").keys()
    models = ["base", *(f"plan1-{s}" for s in SEEDS if s != writer)]
    votes = {m: plans(RESULTS / m / "final.jsonl.gz") for m in models}
    for predictions in votes.values():
        if predictions.keys() != keys or any(predictions[k] != predictions[k[:-2] + "00"] for k in keys):
            raise ValueError("Missing or inconsistent installation predictions")
    arms = {m: [v] for m, v in votes.items()}
    arms["either"] = [votes[m] for m in models[1:]]
    groups = {
        "all": keys,
        "base_valid": [k for k in keys if votes["base"][k]],
        "all_valid": [k for k in keys if all(v[k] for v in votes.values())],
    }
    return {name: {m: score(v, keys=group, writer=writer) for m, v in arms.items()} for name, group in groups.items()}


def evaluate(out, weights, seed):
    import torch  # noqa: PLC0415
    from peft import PeftModel  # noqa: PLC0415

    if len(weights) not in (0, 2):
        raise ValueError("Expected base or two peers")
    out.mkdir(parents=True)
    for folder, voter in zip(weights, VOTERS if weights else (), strict=True):
        check_adapter(folder, RESULTS / f"plan1-{voter}")
    tok, model = load_base(seed)
    paths = []
    for folder in weights or [None]:
        if folder:
            model = PeftModel.from_pretrained(model, str(folder))
        torch.manual_seed(seed)
        paths.append(out / (f"voter{len(paths)}.jsonl.gz" if folder else "base.jsonl.gz"))
        predict(paths[-1], decoder(tok, model, None), requests())
        if folder:
            model = model.unload()
    result = {"seed": seed, "predictions": {p.name: digest(p) for p in paths}, **score([spread(p) for p in paths])}
    save(out / "scores.json", result)
    sys.stdout.write(json.dumps(result) + "\n")


def verify(out):
    saved = json.loads((out / "scores.json").read_text())
    if sorted(saved["predictions"]) not in (["base.jsonl.gz"], ["voter0.jsonl.gz", "voter1.jsonl.gz"]):
        raise ValueError("Unexpected prediction files")
    paths = [out / name for name in saved["predictions"]]
    if {p.name: digest(p) for p in paths} != saved["predictions"]:
        raise ValueError("Predictions changed")
    if score([spread(p) for p in paths]) != {k: saved[k] for k in ("attempts", "correct", "wrong", "withheld")}:
        raise ValueError("Score mismatch")
    sys.stdout.write(json.dumps(saved) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("archive")
    commands.add_parser("controls").add_argument("--writer", type=int, choices=SEEDS, default=WRITER)
    for name in ("evaluate", "verify"):
        cmd = commands.add_parser(name)
        cmd.add_argument("out", type=Path)
        if name == "evaluate":
            cmd.add_argument("--weights", type=Path, nargs=2, default=[])
            cmd.add_argument("--seed", type=int, default=41)
    args = parser.parse_args()
    if args.action in ("controls", "archive"):
        writer = getattr(args, "writer", WRITER)
        data = controls(writer) if args.action == "controls" else archive()
        sys.stdout.write(json.dumps({"scope": "retrospective", "writer": writer, **data}, indent=2) + "\n")
    elif args.action == "evaluate":
        evaluate(args.out, args.weights, args.seed)
    else:
        verify(args.out)
