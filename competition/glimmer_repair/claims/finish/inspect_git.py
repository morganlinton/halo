"""Check three specific delivery facts in a trusted Git checkout without changing its index or refs."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

from .git_check import check


def inspect(repo, branch, path, expected, query_origin=False):
    if not re.fullmatch("[0-9a-f]{64}", expected):
        raise ValueError("Supply the expected SHA-256 from an independent specification")
    file = PurePosixPath(path)
    if file.is_absolute() or ".." in file.parts or str(file) != path or not file.name or ":" in path:
        raise ValueError("Use a repository-relative file path")
    env = {
        k: v
        for k, v in os.environ.items()
        if k
        not in {
            "GIT_DIR",
            "GIT_COMMON_DIR",
            "GIT_WORK_TREE",
            "GIT_INDEX_FILE",
            "GIT_NAMESPACE",
            "GIT_OBJECT_DIRECTORY",
            "GIT_ALTERNATE_OBJECT_DIRECTORIES",
        }
    }
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1")

    def git(*args):
        return subprocess.run(
            ["git", "--literal-pathspecs", "-c", "core.fsmonitor=false", *args],
            cwd=repo,
            env=env,
            check=True,
            capture_output=True,
            timeout=30,
        ).stdout

    git("check-ref-format", "refs/heads/" + branch)
    if git("rev-parse", "--show-prefix").strip():
        raise ValueError("Run against the checkout root")
    head = git("rev-parse", "--verify", "HEAD").decode().strip()
    entry = git("ls-tree", "-z", head, "--", path)
    actual = "missing"
    if entry:
        mode, kind, oid = entry.split(b"\t", 1)[0].split()
        if kind != b"blob" or mode not in (b"100644", b"100755"):
            raise ValueError("Expected a regular committed file")
        actual = hashlib.sha256(git("cat-file", "blob", oid.decode())).hexdigest()
    ref = "refs/heads/" + branch
    refs = None
    if query_origin:
        refs = git("ls-remote", "--refs", "origin", ref).decode()
    status = git("status", "--porcelain=v1", "--untracked-files=all", "--ignore-submodules=none")
    if git("rev-parse", "--verify", "HEAD").decode().strip() != head:
        raise ValueError("HEAD moved during inspection")
    marks = check(head, branch, refs, actual, expected, "dirty" if status else "")
    remote = next((line.split("\t")[0] for line in (refs or "").splitlines() if line.endswith("\t" + ref)), None)
    return {
        "local_head": head,
        "queried_origin": query_origin,
        "branch": branch,
        "observed_tip": remote,
        "path": path,
        "expected_sha256": expected,
        "committed_sha256": actual,
        "marks": marks,
        "three_checks_verified": all(v == "P" for v in marks.values()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("branch")
    parser.add_argument("path")
    parser.add_argument("expected_sha256")
    parser.add_argument(
        "--query-origin",
        action="store_true",
        help="Read the live branch advertisement from the trusted checkout's origin",
    )
    args = parser.parse_args()
    try:
        result = inspect(args.repo, args.branch, args.path, args.expected_sha256, args.query_origin)
    except (ValueError, OSError, subprocess.SubprocessError):
        parser.error(
            "Could not verify this snapshot. Check the repository, branch, path, expected digest and remote access."
        )
    sys.stdout.write(json.dumps(result, indent=2) + "\n")
    return 0 if result["three_checks_verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
