"""Exploratory seed 137. Predict a transformation and execute it on the public input."""

import argparse
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

from ...probe import write
from ..evidence.run import digest, train
from ..run import decoder, load_base, rollout
from ..work import apply
from .practice import measure, teacher
from .score import report
from .tasks import ROOT, Episode, practice, reference, suites

SEED = 137


class Program(Episode):
    expression = None

    def messages(self):
        messages = self.case.messages()
        text = messages[-1]["content"]
        extra = (
            "On the first turn you may write PLAN followed by one allowed expression on x. "
            "It predicts the required transformation, evaluates it on the customer input and runs PROBE. "
            "Compare actual outputs with your prediction and the requirement. Probe after repairs before checking. "
        )
        text = text.replace("After PROBE you may", extra + "After PROBE you may")
        if self.expression is not None:
            text = text.replace(
                "History\n-- PROBE", f"History\nPLAN {self.expression} (predicted {self.forecast!r})", 1
            )
        messages[-1]["content"] = text
        return messages

    def step(self, raw):
        if not self.history and raw.startswith("PLAN "):
            expr = raw[5:].strip()
            try:
                predicted = apply(expr, self.case.ticket.probe())
            except (ValueError, SyntaxError):
                pass
            else:
                self.expression = expr
                self.forecast = predicted
                self.case.step("-- PROBE")
                self.history.append((raw, self.case.history[-1][1]))
                return
        self.case.step(raw)
        self.history.append((raw, self.case.history[-1][1]))


def sessions():
    return {
        name + "/" + key: Program(s, name == "blind") for name, group in suites().items() for key, s in group.items()
    }


def lessons():
    rows = []
    for s in practice().values():
        e = Program(s)
        raw = "PLAN " + reference(s)
        rows.append({"messages": e.messages() + [{"role": "assistant", "content": raw}]})
        e.step(raw)
        if e.forecast != s.ticket.expected(s.ticket.probe()):
            raise ValueError("Wrong teaching prediction")
        rows.extend(teacher(e, False))
    random.Random(41).shuffle(rows)
    return rows


def prepare(root):
    folder = root / "program"
    folder.mkdir(parents=True)
    write(folder / "vanilla.jsonl", lessons())
    (root / "training.json").write_text(json.dumps(measure(root, ("program",)), indent=2) + "\n")


def run(out):
    out.mkdir(parents=True)
    subprocess_args = [sys.executable, "-m", __package__ + ".executable", "prepare", str(out)]

    subprocess.run(subprocess_args, check=True)
    train(out, out, "program", SEED, expected_steps=10)
    tok, model = load_base()
    path = out / "program-137.jsonl"
    rollout(path, decoder(tok, model, str(out / "program-137")), states=sessions(), batch_size=16)
    path.with_suffix(".complete").write_text(digest(path) + "\n")


def score(root, record, seed=SEED):
    folder = root / f"program-{seed}"
    state = json.loads((folder / "trainer_state.json").read_text())
    cfg = yaml.safe_load((folder / "config.yaml").read_text())
    if state["global_step"] != 10 or state["epoch"] != 1 or cfg["seed"] != seed or cfg["data_seed"] != seed:
        raise ValueError("Wrong pilot training record")
    info = json.loads((root / "training.json").read_text())["program"]
    with tempfile.TemporaryDirectory() as tmp:
        data = Path(tmp) / "practice.jsonl"
        write(data, lessons())
        if digest(data) != info["sha256"] or info["rows"] != 180 or info["longest"] > 1024:
            raise ValueError("Pilot practice changed")
    p = root / f"program-{seed}.jsonl"
    if digest(p) != p.with_suffix(".complete").read_text().strip():
        raise ValueError("Trace changed")
    result = report(p, factory=sessions)
    dest = p.with_suffix(".json")
    if record and not dest.exists():
        dest.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    if json.loads(dest.read_text()) != result:
        raise ValueError("Scores changed")
    sys.stdout.write(json.dumps(result["totals"]) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("run", "prepare", "score"))
    parser.add_argument("root", type=Path, nargs="?", default=ROOT / "pilot")
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    if args.command == "score":
        score(args.root, args.record)
    else:
        {"run": run, "prepare": prepare}[args.command](args.root)
