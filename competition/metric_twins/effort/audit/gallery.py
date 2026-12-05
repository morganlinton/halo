"""Build a self-contained gallery of recorded predictions and offline checks."""

import argparse
import html
import json
import zipfile
from pathlib import Path

from .binding import demo as binding
from .contracts import demo as contracts
from .log_sweep.six import demo as small
from .policy_sql import demo as policy
from .policy_sql.clarify import demo as clarify
from .policy_sql.crossover import design
from .policy_sql.equivalence import kit as four
from .prompt_check import demo as anchors
from .prompt_check.channel.confirm import demo as fallback
from .retry_lab import demo as retry
from .retry_lab import kit, perfect, verify_csv
from .witness.scope_score import read

HERE = Path(__file__).resolve().parent


def crossover(folder):
    scores = json.loads((folder / "report.json").read_text())
    rows = []
    examples = {}
    for name, metrics in scores.items():
        counts = [metrics[key]["pairs"] for key in design.ARMS]
        rows.append(f"<tr><th>{html.escape(name)}</th><td>{counts[0]}</td><td>{counts[1]}</td></tr>")
        examples[name] = {
            r["id"]: [r["output"], metrics["details"][r["id"]]["counts"]] for r in read(folder / (name + ".jsonl"))
        }
    payload = {
        "answers": examples,
        "prompts": {p["id"]: p["messages"][0]["content"] for p in design.prompts()},
    }
    return "".join(rows), json.dumps(payload, allow_nan=False).replace("<", "\\u003c")


def build(metr, dest):
    dest.mkdir()
    lab = HERE / "retry_lab"
    verify_csv.verify(metr)
    perfect.render(lab / "results", metr, dest / "perfect.html")
    retry.render(lab / "results", dest / "retry.html", metr)
    contracts.render(HERE / "contracts/results", dest / "zero.html")
    binding.render(HERE / "binding/results", dest / "columns.html")
    policy.render(HERE / "policy_sql/results", dest / "policy.html")
    fallback.render(dest / "fallback.html")
    anchors.render(dest / "example.html")
    small.build(dest / "six.html")
    clarify.render(dest / "one-number.html")
    four.build(dest / "four-row.zip")
    (dest / "four.html").write_bytes((HERE / "policy_sql/equivalence/demo.html").read_bytes())
    kit.build(dest / "retry-check.zip")
    with zipfile.ZipFile(dest / "retry-csv.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        archive.write(HERE.parents[3] / "APACHE-2.0.txt", "LICENSE")
        for name in ["audit_csv.py", "example.csv", "CSV.md"]:
            archive.write(lab / name, "README.md" if name == "CSV.md" else name)
    rows, payload = crossover(HERE / "policy_sql/crossover/results")
    template = (HERE / "gallery.html").read_text()
    (dest / "index.html").write_text(template.replace("<!--ROWS-->", rows).replace("/*DATA*/null", payload))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metr", type=Path)
    parser.add_argument("new_directory", type=Path)
    args = parser.parse_args()
    build(args.metr, args.new_directory)
