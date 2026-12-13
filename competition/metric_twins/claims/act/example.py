"""Reproduce the two-file bug with a scripted repair. This example contains no model predictions."""

import argparse
import subprocess
import sys
from pathlib import Path

from .command import sessions


def example(out):
    out.mkdir(parents=True)
    s = sessions()["0-0"]
    lines = [
        "# A passing check can hide an unfinished repair",
        "",
        "This is a scripted example. No model received credit for it.",
        "",
        "Remove exactly one leading v in the library. The command must print the same result.",
        "",
        "| Version | Library on vBeta | Command on vBeta | Command on vvrc |",
        "|---|---|---|---|",
    ]
    observed = []
    for folder, action in [
        ("start", None),
        ("partial", "EDIT clean x.removeprefix('v')"),
        ("finished", "EDIT display x"),
    ]:
        if action:
            s.step(action)
        s.step("CHECK")
        if folder == "finished":
            s.step("DONE")
        path = out / folder
        s.save(path)
        values = []
        for args in [
            ["-c", "from library import clean; print(clean('vBeta'))"],
            ["cli.py", "vBeta"],
            ["cli.py", "vvrc"],
        ]:
            values.append(
                subprocess.check_output([sys.executable, "-E", "-s", "-S", *args], cwd=path, text=True).strip()
            )
        observed.append(values)
        lines.append("| " + " | ".join([folder, *values]) + " |")
    if observed != [["vBeta", "Beta", "vrc"], ["Beta", "Beta", "rc"], ["Beta", "Beta", "vrc"]]:
        raise ValueError("Unexpected demonstration")
    lines.extend(
        [
            "",
            "The first edit fixed the library. The command still removed a second v. The simple check passed because vBeta has only one leading v.",
            "",
            "Run these commands from this folder to see the difference.",
            "",
            "\x60\x60\x60sh",
            "python3 partial/cli.py vvrc",
            "python3 finished/cli.py vvrc",
            "\x60\x60\x60",
            "",
        ]
    )
    (out / "README.md").write_text("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    example(parser.parse_args().out)
