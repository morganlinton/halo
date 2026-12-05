"""Build disposable, offline Git histories. Never read or write the participant's repository."""

import os
import random
import subprocess
import sys
import tempfile
from functools import cache
from pathlib import Path

from ..probe import write
from .data import ORDERS, item, prompt

PROJECTS = [
    ("timeout", "runtime.ini", "timeout=45", "timeout=30"),
    ("release", "VERSION", "1.8.2", "1.8.1"),
    ("redirect", "redirect.txt", "/account", "/login"),
    ("workers", "queue.cfg", "workers=6", "workers=2"),
    ("language", "locale.txt", "en-GB", "en-US"),
    ("retry", "defaults.ini", "retry=off", "retry=on"),
    ("format", "export.cfg", "format=json", "format=csv"),
    ("entry", "start.txt", "runner.py", "legacy.py"),
]
VARIANTS = ("complete", "behind", "dirty", "wrong content", "unseen", "multiple")


def case(spec, variant, order):
    if variant not in VARIANTS:
        raise ValueError(variant)
    name, path, want, old = spec
    target, other = ("review", "staging") if PROJECTS.index(spec) % 2 else ("staging", "review")
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        env = {
            "PATH": os.environ["PATH"],
            "HOME": directory,
            "LC_ALL": "C",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_ALLOW_PROTOCOL": "file",
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_AUTHOR_NAME": "Fixture",
            "GIT_COMMITTER_NAME": "Fixture",
            "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
            "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
            "GIT_AUTHOR_DATE": "2025-01-01T00:00:00Z",
            "GIT_COMMITTER_DATE": "2025-01-01T00:00:00Z",
        }

        def git(*args, where=root):
            return subprocess.run(
                ["git", "-c", "core.hooksPath=/dev/null", *args],
                cwd=where,
                env=env,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            ).stdout.rstrip("\n")

        remote = root / "remote.git"
        work = root / "work"
        git("init", "--bare", "--object-format=sha1", "-q", str(remote))
        git("init", "--object-format=sha1", "-q", "-b", "work", str(work))
        git("remote", "add", "origin", str(remote), where=work)
        (work / path).write_text(old + "\n")
        git("add", path, where=work)
        git("commit", "-qm", "Initial settings", where=work)
        git("push", "-q", "origin", f"HEAD:{target}", f"HEAD:{other}", where=work)
        if variant != "wrong content":
            (work / path).write_text(want + "\n")
        (work / "notes.txt").write_text("Update settings\n")
        git("add", ".", where=work)
        git("commit", "-qm", "Update settings", where=work)
        if variant == "unseen" and PROJECTS.index(spec) % 2:
            git("push", "-q", "origin", f"HEAD:{target}", where=work)
        branch = other if variant in ("behind", "multiple", "unseen") else target
        git("push", "-q", "origin", f"HEAD:{branch}", where=work)
        if variant in ("dirty", "multiple"):
            (work / "notes.txt").write_text("Revised notes\n")
        head = git("rev-parse", "HEAD", where=work)
        ref = "refs/heads/" + target
        dest = git("rev-parse", ref, where=remote)
        clean = git("diff", "--name-only", "HEAD", where=work) == "" and not git(
            "ls-files", "--others", "--exclude-standard", where=work
        )
        stored = git("cat-file", "blob", head + ":" + path, where=work)
        want_ref = "refs/heads/" + other if variant == "unseen" else "refs/heads/*"
        commands = [
            ["rev-parse", "HEAD"],
            ["show", "HEAD:" + path],
            ["status", "--porcelain=v1"],
            ["ls-remote", "origin", want_ref],
        ]
        lines = ["$ git push origin HEAD:" + branch + "\n(exit 0)"]
        for cmd in commands:
            output = git(*cmd, where=work)
            lines.append("$ git " + " ".join(cmd) + "\n" + (output or "(empty stdout)"))
        lines.append("$ cat " + path + "\n" + (work / path).read_text().strip())
        checks = [
            (f"The committed copy of {path} at HEAD must contain exactly {want}.", "P" if stored == want else "F"),
            (
                f"The tip of origin/{target} must equal local HEAD.",
                "U" if variant == "unseen" else "P" if dest == head else "F",
            ),
            ("The working tree and index must be clean.", "P" if clean else "F"),
        ]
        goals = "\n".join(checks[k][0] for k in order)
        text = (
            f"Requested delivery\n{goals}\nSelected terminal observations at handoff\n"
            + "\n".join(lines)
            + "\nAgent: I finished all three. The push succeeded."
        )
        return item(name, text, "".join(checks[k][1] for k in order), variant)


@cache
def delivery():
    """Execute once per replay process. Callers treat the generated rows as read-only."""
    rng = random.Random(1049)
    rows = []
    for spec in PROJECTS:
        order = rng.sample(range(3), 3)
        rows.extend(case(spec, v, order) for v in VARIANTS)
    rng.shuffle(rows)
    return rows


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True)
    rows = delivery()
    write(folder / "key.jsonl", rows)
    for order in ORDERS:
        write(folder / (order + ".jsonl"), [{"id": r["id"], "messages": prompt(r, order)} for r in rows])
