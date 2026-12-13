"""Prospective transfer to four new operation pairs. Freeze before inference."""

import argparse
import gzip
import json
import sys
from pathlib import Path

from ...run import decoder, load_base, rollout
from .prompted import Guided
from .retry_review import decide
from .review import plans
from .run import digest
from .teacher import demonstration
from .world import ROOT, Episode, Ticket, grade, load


class Fresh(Ticket):
    @property
    def ops(self):
        a, b, c, d = self.letters
        lead = ("lead", a, "")
        tail = ("tail", a, "")
        return (
            ([(a, b), (b, c)], [(b, c), (a, b)]),
            ([lead, tail], [lead, lead]),
            ([(c, a), lead], [lead, (c, a), tail]),
            ([(b, c), (c, "")], [(c, ""), (b, d)]),
        )[self.family][self.direction]


def requests(letters):
    a, b, c, d = map(repr, letters)
    return (
        (
            f"Globally map {a} to {b}, then map every {b} to {c}, including new ones.",
            f"Globally map {b} to {c}, then map every {a} to {b}.",
        ),
        (
            f"Clip one leading {a} if present, then one trailing {a} if present.",
            f"Clip one leading {a} if present, then try the same left trim once more.",
        ),
        (
            f"Turn all {c} into {a}. Then remove a single initial {a} if present.",
            f"Remove a single initial {a} if present. Turn all {c} into {a}. Finally drop one terminal {a} if present.",
        ),
        (
            f"Rename all {b} to {c}, then erase every {c}, including replacements.",
            f"Erase every {c}, then rename all {b} to {d}.",
        ),
    )


def sessions():
    states = {}
    for family in range(4):
        for depth, letters in enumerate(("JQ7Z", "W4KM", "8BFX", "N2YG")):
            names = ("pack_record", "pack_alias") if depth % 2 else ("read_stamp", "read_shadow")
            for direction, text in enumerate(requests(letters)[family]):
                ticket = Fresh(family, letters, names, text, direction, depth)
                for a in (0, 1):
                    for b in (0, 1):
                        states[f"{family}-{depth}/{direction}/{a}{b}"] = Episode(ticket, (a, b))
    return states


def verify():
    seen = {text for split in ("train", "dev", "final") for row in load(split) for text in row["requests"]}
    states = sessions()
    for key, state in states.items():
        ticket = state.ticket
        if ticket.text in seen:
            raise ValueError("Repeated request")
        other = states[key.replace("/0/", "/1/")].ticket
        if not ticket.direction and ticket.expected(ticket.probe()) == other.expected(ticket.probe()):
            raise ValueError("Indistinguishable requests")
        list(demonstration(state, "compare"))
        if not grade(state)["targeted"]:
            raise ValueError(f"Unsolved installation {key}")
    return len(states)


def generate(out, weights):
    from peft import PeftModel  # noqa: PLC0415

    out.mkdir(parents=True)
    tok, model = load_base()
    states = sessions()
    unique = {k: e for k, e in states.items() if k.endswith("/00")}
    for name, seed in (("guided", None), ("second", 547), ("third", 593), ("writer", 503)):
        if seed:
            path = weights / f"plan-{seed}"
            expected = (ROOT / f"results/plan1-{seed}/weights.sha256").read_text().strip()
            if digest(path / "adapter_model.safetensors") != expected:
                raise ValueError("Wrong adapter")
            model = PeftModel.from_pretrained(model, str(path))
        choose = decoder(tok, model, None)
        raw = out / (name + ".jsonl")
        if name == "writer":
            rollout(raw, choose, states=states, batch_size=24)
        else:
            keys = list(unique)
            with raw.open("x") as stream:
                for i in range(0, len(keys), 24):
                    batch = keys[i : i + 24]
                    prompts = [unique[k] if seed else Guided(unique[k]) for k in batch]
                    for key, (action, tokens) in zip(batch, choose(prompts), strict=True):
                        stream.write(json.dumps({"id": key, "action": action, "tokens": tokens}) + "\n")
        raw.with_suffix(".jsonl.gz").write_bytes(gzip.compress(raw.read_bytes(), mtime=0))
        if seed:
            model = model.unload()


def replay_writer(path):
    states = sessions()
    for line in gzip.decompress(path.read_bytes()).splitlines():
        row = json.loads(line)
        state = states[row["id"]]
        state.step(row["action"])
        if state.history[-1][1] != row["feedback"]:
            raise ValueError("Feedback mismatch")
    return states


def score(root):
    states = replay_writer(root / "writer.jsonl.gz")
    if any(not e.done and len(e.history) != 7 for e in states.values()):
        raise ValueError("Incomplete writer rollout")
    reviews = []
    for name in ("guided", "second", "third"):
        predictions = plans(root / (name + ".jsonl.gz"))
        reviews.append({k: predictions[k.rsplit("/", 1)[0] + "/00"] for k in states})
    return decide(states, reviews[0], reviews[1:])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "fresh_results")
    parser.add_argument("--generate", type=Path)
    parser.add_argument("--teacher-only", action="store_true")
    args = parser.parse_args()
    count = verify()
    if args.generate:
        generate(args.out, args.generate)
    summary = {"teacher": count}
    if not args.teacher_only:
        summary["policies"] = score(args.out)
    sys.stdout.write(json.dumps(summary, indent=2, sort_keys=True) + "\n")
