"""Balance agreement cases and preserve every turn across three supervision conditions."""

import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

from ......generate import dump_rows
from .....choices.build import SYSTEM
from ....retry_lab.data import arc_rows
from ..transfer import design
from .rules import practice, quiz

ARMS = ("single", "twin", "shuffled")
SOURCES = ("base", "variety-41")
SYSTEM_TURN = {"role": "system", "content": SYSTEM}
GUIDE = """Calculate the contribution of ONE concrete issue before averaging. Return only one signed integer. For a share, probability or event return 1 if the event happens on this issue, else 0. For a bill or reward return the amount. Green means success and red means failure. Use the specified backup only when the policy calls for it. Ignore the unused alternative. Example: a red opener costs 10 and the requested backup passes for 6. If we retry misses, total spend is 16, the extra bill is 6 and the rescue indicator is 1."""
ROUTES = ("The same agent supplies the backup.", "The other agent supplies the backup.")


def message(question, attempts):
    lines = [
        f"{name}: {'green' if a else 'red'}, {x} tokens"
        for name, (a, x) in zip(("Opener", "Same agent backup", "Other agent backup"), attempts, strict=True)
    ]
    return {"role": "user", "content": "\n".join([GUIDE, *lines, question])}


def draw(rng, costs):
    return [(rng.randrange(2), rng.choice(costs)) for _ in range(3)]


def practice_pairs():
    rng = random.Random(89127)
    rows = []
    seen = set()
    for j in range(12):
        for i in range(24):
            m = (i // 2) % 2
            for _ in range(10000):
                n = rng.randint(5, 120)
                attempts = draw(rng, [n - 1, n, n + 1, rng.randint(1, 160), rng.randint(1, 160)])
                pair = practice(n, *attempts[0], *attempts[m + 1])[j]
                key = (m, tuple(attempts))
                if key not in seen and (pair[0][1] != pair[1][1]) == bool(i % 2):
                    seen.add(key)
                    break
            else:
                raise ValueError(j)
            turns = [
                [SYSTEM_TURN, message(ROUTES[m] + " " + q, attempts), {"role": "assistant", "content": str(y)}]
                for q, y in pair
            ]
            rng.shuffle(turns)
            rows.append((j, *turns))
    rng.shuffle(rows)
    return rows


def training():
    pairs = practice_pairs()
    # Rotate within the second position by one family. Its position and multiplicity stay fixed.
    by_family = {j: [b for k, _, b in pairs if k == j] for j in range(12)}
    rows = {arm: [] for arm in ARMS}
    for j, a, b in pairs:
        rows["single"].extend([{"messages": a}, {"messages": b}])
        rows["twin"].append({"messages": a + b})
        rows["shuffled"].append({"messages": a + by_family[(j + 1) % 12].pop()})

    def turns(arm):
        return Counter(
            json.dumps(r["messages"][i : i + 3], sort_keys=True)
            for r in rows[arm]
            for i in range(0, len(r["messages"]), 3)
        )

    if not turns("single") == turns("twin") == turns("shuffled"):
        raise ValueError("Different supervision")
    return rows


def fresh():
    rng = random.Random(110723)
    seen = set()
    for group in range(32):
        rep, j = divmod(group, 8)
        for m in (0, 1):
            for different in (0, 1):
                for _ in range(10000):
                    attempts = draw(rng, [9, 19, 27, 39, 40, 41, 53, 61, 81])
                    pair = quiz(*attempts[0], *attempts[1 + m])[j]
                    if tuple(attempts) not in seen and (pair[0][-1] != pair[1][-1]) == bool(different):
                        seen.add(tuple(attempts))
                        break
                else:
                    raise ValueError(j)
                for side, row in enumerate(pair):
                    for w in (0, 1):
                        route = (
                            ("Use the opener's own retry.", "Hand any backup work to the alternate agent.")[m]
                            if w
                            else ROUTES[m]
                        )
                        yield (
                            f"quiz/{rep}/{j}/{m}/{different}/{side}/{w}",
                            message(route + " " + row[w], attempts),
                            row[-1],
                        )


def downstream(root):
    report = json.loads((root / "report.json").read_text())
    questions = {r["id"]: r["messages"][0]["content"].split("Now answer this request. ")[1] for r in design.prompts()}
    for source in SOURCES:
        for k, v in report[source]["choices"].items():
            if "example" in v:
                # No expected number, candidate SQL or prior outcome enters the verifier prompt.
                yield source + "/" + k, message(questions[k], v["example"]["attempts"])


def prompts(root):
    return [{"id": k, "messages": [q]} for k, q in [*((k, q) for k, q, _ in fresh()), *downstream(root)]]


def write_training(root):
    root.mkdir()
    for arm, rows in training().items():
        folder = root / arm
        folder.mkdir()
        dump_rows(folder / ("vanilla.jsonl" if arm == "single" else "paired.jsonl"), rows)


def encode(root, snapshot=None):
    from transformers import AutoTokenizer  # noqa: PLC0415

    from ......muse.predict import MODEL, REVISION, TEMPLATE  # noqa: PLC0415

    tok = AutoTokenizer.from_pretrained(snapshot or MODEL, revision=REVISION)
    tok.chat_template = TEMPLATE.read_text()
    stats = {}
    for arm in ARMS:
        path = next((root / arm).glob("*.jsonl"))
        lengths = []
        for line in path.read_text().splitlines():
            turns = json.loads(line)["messages"]
            text = tok.apply_chat_template(turns, tokenize=False)
            if text.count("<|start|>assistant to=user<|message|>") != len(turns) // 3:
                raise ValueError("Assistant span mismatch")
            lengths.append(len(tok.encode(text, add_special_tokens=False)))
        stats[arm] = {
            "tokens": sum(lengths),
            "longest": max(lengths),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
    counts = [r["tokens"] for r in stats.values()]
    if max(counts) > 1.02 * min(counts) or max(r["longest"] for r in stats.values()) > 1024:
        raise ValueError(stats)
    return stats


if __name__ == "__main__":
    root = Path(sys.argv[1])
    write_training(root)
    requested = [json.loads(line) for line in Path("/input/questions.jsonl").read_text().splitlines()]
    if any(
        set(row) != {"id", "messages"} or len(row["messages"]) != 1 or row["messages"][0]["role"] != "user"
        for row in requested
    ):
        raise ValueError("Expected question-only inputs")
    dump_rows(root / "prompts.jsonl", requested + arc_rows(Path("/input/arc.jsonl")))
    sys.stdout.write(json.dumps(encode(root), indent=2) + "\n")
