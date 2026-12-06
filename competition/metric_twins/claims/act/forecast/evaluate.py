"""Score original Glimmer and one local adapter in the same process, with fresh output files."""

import argparse
import json
import sys
from pathlib import Path

from ....muse.predict import MODEL, REVISION
from ..evidence.run import digest
from ..run import decoder, load_base, rollout
from . import executable, repeat, scope
from .certify import inspect_states
from .follow_score import scope_counts
from .score import report
from .tasks import sessions


def evaluate(out, adapter, program=False):
    from peft import PeftModel  # noqa: PLC0415

    out.mkdir(parents=True)
    meta = {
        "model": MODEL,
        "revision": REVISION,
        "adapter_sha256": digest(adapter / "adapter_model.safetensors"),
        "config_sha256": digest(adapter / "adapter_config.json"),
        "program": program,
    }
    (out / "identity.json").write_text(json.dumps(meta, indent=2) + "\n")
    tok, model = load_base()
    for name in ("base", "adapter"):
        if name == "adapter":
            model = PeftModel.from_pretrained(model, str(adapter))
        evaluate_checkpoint(out, name, tok, model, program)


def evaluate_checkpoint(out, name, tok, model, program):
    tests = [("first", executable.sessions if program else sessions, 16)]
    tests.append(("scope", repeat.scope_sessions if program else scope.sessions, 24))
    choose = decoder(tok, model, None)
    for suite, factory, batch in tests:
        path = out / f"{suite}-{name}.jsonl"
        states = factory()
        rollout(path, choose, states=states, batch_size=batch)
        path.with_suffix(".complete").write_text(digest(path) + "\n")
        scores = report(path, factory=factory)
        proof = inspect_states(states, scores["records"])
        path.with_suffix(".proof.json").write_text(json.dumps(proof, indent=2, sort_keys=True) + "\n")
        scores["exact"] = proof["counts"]
        if suite == "scope":
            scores["scope"] = scope_counts(path, scores["records"], factory)
        path.with_suffix(".json").write_text(json.dumps(scores, indent=2, sort_keys=True) + "\n")
        sys.stdout.write(name + " " + json.dumps({k: v for k, v in scores.items() if k != "records"}) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("adapter", type=Path)
    parser.add_argument("--program", action="store_true", help="Use the exploratory PLAN interface for both models")
    args = parser.parse_args()
    evaluate(args.out, args.adapter, args.program)
