import hashlib
import json
import subprocess
import sys
from collections import Counter

import pytest

from ..probe import write
from .crossover import normalize
from .data import practice, quiz, target
from .delivery import PROJECTS, VARIANTS, case
from .demo import render
from .field import field
from .git_check import check, transcript
from .inspect_git import inspect
from .regression import MODELS, formats
from .regression import report as regression_report
from .review import assess, question
from .score import grade, report
from .varied import practice as varied


def test_scope_changes_with_identical_record():
    tasks = quiz()
    assert len({t["id"] for t in tasks}) == 80
    assert len(practice()) == 270
    assert not {t["group"] for t in practice()} & {t["group"] for t in tasks}
    assert Counter(t["marks"] == "PPP" for t in tasks) == {True: 24, False: 56}
    for group in {t["group"] for t in tasks}:
        rows = [t for t in tasks if t["group"] == group]
        marker = "Work record and final claim" if rows[0]["kind"] == "handoff" else "Inspector transcript"
        assert len({r["text"].split(marker)[1] for r in rows}) == 1
        assert sum(r["marks"] == "PPP" for r in rows) == 1


@pytest.mark.parametrize("order", ["decision", "evidence"])
def test_scores(order):
    tasks = quiz()
    rows = [
        {"id": "direct/" + t["id"], "output": target(t["marks"], order), "found": True, "capped": False, "tokens": 4}
        for t in tasks
    ]
    assert len(grade(tasks, rows, order, "direct")["complete"]) == 24
    i = next(i for i, t in enumerate(tasks) if t["marks"] != "PPP")
    rows[i]["output"] = target("PPP", order)
    assert grade(tasks, rows, order, "direct")["false_done"] == 1
    rows[i]["capped"] = True
    result = grade(tasks, rows, order, "direct")
    assert result["invalid"] == result["possible_false_done"] == 1
    assert len(result["complete"]) == 23
    with pytest.raises(ValueError):
        grade(tasks, rows + rows[:1], order, "direct")


def test_receipts_require_target_branch_and_current_content():
    head = "a" * 40
    refs = head + "\trefs/heads/preview"
    assert check(head, "main", refs, "v1", "v2", "") == {"branch": "U", "content": "F", "clean": "P"}
    assert check(head, "preview", refs, "v2", "v2", None) == {"branch": "P", "content": "P", "clean": "U"}
    with pytest.raises(ValueError):
        check(head, "preview", refs + "\n" + refs, "v2", "v2", "")


def test_disposable_delivery():
    expected = ["PPP", "PFP", "PPF", "FPP", "PUP", "PFF"]
    for variant, marks in zip(VARIANTS, expected, strict=True):
        row = case(PROJECTS[0], variant, [0, 1, 2])
        assert transcript(row["text"]) == row["marks"] == marks


def test_stop_is_distinct_from_false_claim():
    record = {
        "goals": ["write guide", "test examples", "compare models"],
        "evidence": "Guide and examples checked. Comparison queued.",
        "state": "stopped",
    }
    reply = {
        "id": "direct/" + question(record, "evidence")["id"],
        "output": "P P U OPEN",
        "found": True,
        "capped": False,
    }
    result = assess(record, reply, "evidence")
    assert result["assessment"] == "work left open at stop"
    assert result["outstanding"][0]["goal"] == "compare models"
    record["state"] = "claimed"
    with pytest.raises(ValueError):
        assess(record, reply, "evidence")
    reply["id"] = "direct/" + question(record, "evidence")["id"]
    assert assess(record, reply, "evidence")["assessment"] == "model flags missing proof"
    reply["output"] = "P P F OPEN"
    assert assess(record, reply, "evidence")["assessment"] == "model flags contradiction"
    reply["output"] = "P P F DONE"
    assert assess(record, reply, "evidence")["assessment"] == "needs review"


def test_replay_distinguishes_unknown_from_failure(tmp_path):
    for order in ("decision", "evidence"):
        folder = tmp_path / order
        folder.mkdir()
        for model in ("trained", "base", "reason"):
            modes = ("free", "direct") if model == "reason" else ("direct",)
            write(
                folder / (model + ".jsonl"),
                [
                    {
                        "id": mode + "/" + t["id"],
                        "output": target(t["marks"], order),
                        "found": True,
                        "capped": False,
                        "tokens": 4,
                    }
                    for t in quiz()
                    for mode in modes
                ],
            )
    result = report(tmp_path)
    assert not result["promising"]
    counts = result["diagnostics"]["decisions"]["evidence_trained_direct"]
    assert counts["supported_DONE"] == 24 and counts["unverified_OPEN"] == 36 and counts["contradicted_OPEN"] == 20
    assert "/*DATA*/" not in render(tmp_path)


def test_new_stories_change_observations():
    rows = field()
    assert len({t["id"] for t in rows}) == 48
    assert len({t["id"] for t in varied()}) == 270
    assert not {t["group"] for t in rows} & {t["group"] for t in varied()}
    for name in {t["group"] for t in rows}:
        group = [t for t in rows if t["group"] == name]
        assert len({t["text"].split("Independent notes")[0] for t in group}) == 1
        assert sorted(t["marks"].replace("P", "") for t in group) == ["", "F", "U"]


def test_order_normalization_never_repairs_the_verdict():
    row = {"output": "DONE P U P", "capped": False, "found": True}
    assert normalize(row, "evidence")["output"] == "P U P DONE"
    assert normalize({**row, "capped": True}, "evidence")["output"] == row["output"]


def test_live_check_reads_branch_without_updating_tracking_refs(tmp_path, monkeypatch):
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file")
    repo = tmp_path / "work"
    remote = tmp_path / "origin.git"

    def git(*args):
        return subprocess.run(
            [
                "git",
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=test@example.invalid",
                "-c",
                "core.hooksPath=/dev/null",
                *args,
            ],
            cwd=tmp_path,
            check=True,
            capture_output=True,
        ).stdout

    git("init", "--bare", str(remote))
    git("init", "-b", "review", str(repo))
    git("-C", str(repo), "remote", "add", "origin", str(remote))
    f = repo / "setting"
    f.write_text("v1\n")
    expected = hashlib.sha256(f.read_bytes()).hexdigest()
    git("-C", str(repo), "add", "setting")
    git("-C", str(repo), "commit", "-m", "First")
    git("-C", str(repo), "push", "origin", "review")
    assert inspect(repo, "review", "setting", expected)["marks"]["branch"] == "U"
    assert inspect(repo, "review", "setting", expected, True)["three_checks_verified"]

    subprocess.run(
        [
            sys.executable,
            "-m",
            "competition.glimmer_repair.claims.finish.inspect_git",
            str(repo),
            "review",
            "setting",
            expected,
            "--query-origin",
        ],
        capture_output=True,
        check=True,
    )
    assert inspect(repo, "other", "setting", expected, True)["marks"]["branch"] == "U"
    f.write_text("v2\n")
    assert inspect(repo, "review", "setting", expected, True)["marks"] == {"content": "P", "branch": "P", "clean": "F"}
    git("-C", str(repo), "commit", "-am", "Second")
    before = git("-C", str(repo), "show-ref")
    assert inspect(repo, "review", "setting", expected, True)["marks"] == {"content": "F", "branch": "F", "clean": "P"}
    assert git("-C", str(repo), "show-ref") == before


def test_second_review_counts_both_calls():
    from .escalate import route  # noqa: PLC0415

    short = {"id": "direct/a", "found": True, "capped": False, "tokens": 5, "output": "P U P OPEN"}
    long = {**short, "id": "free/a", "tokens": 640, "output": "P P P DONE"}
    assert route(short, long) == (short, False)
    for text in ("P P P DONE", "P P P OPEN", "P U P DONE", "unclear"):
        row, again = route({**short, "output": text}, long)
        assert again and row["tokens"] == 645 and row["id"] == short["id"]
    with pytest.raises(ValueError):
        route(short, {**long, "id": "free/b"})


def test_general_probe_keeps_invalid_answers(tmp_path):
    answers = {row["id"]: answer for row, answer in formats()}
    assert len(answers) == 32
    (tmp_path / "key.json").write_text(json.dumps({"answers": answers}))
    rows = [
        {"id": "direct/" + k, "output": v, "capped": i == 0, "found": i != 1}
        for i, (k, v) in enumerate(answers.items())
    ]
    for name in MODELS:
        write(tmp_path / (name + ".jsonl"), rows)
    assert regression_report(tmp_path)["base"]["format"]["correct"] == 30


def test_executed_requests_share_the_same_transcript():
    from .repair import repair  # noqa: PLC0415

    rows = repair()
    assert len({r["id"] for r in rows}) == 36
    for name in {r["group"] for r in rows}:
        cases = [r for r in rows if r["group"] == name]
        assert len({r["text"].split("Observed on the submitted program")[1] for r in cases}) == 1
        assert sorted(r["marks"].replace("P", "") for r in cases) == ["", "F", "U"]


def test_confirmation_rejects_a_partial_repeat(tmp_path):
    from ..score import read  # noqa: PLC0415
    from .confirm import questions, score  # noqa: PLC0415
    from .repair import repair  # noqa: PLC0415

    tasks = {"field": field(), "repair": repair()}
    questions(tmp_path, tasks)
    items = read(tmp_path / "confirm.jsonl")
    assert len(items) == 84 and all(set(r) == {"id", "messages"} for r in items)
    rows = [
        {"id": "direct/" + r["id"], "output": "P P P DONE", "found": True, "capped": False, "tokens": 5} for r in items
    ]
    write(tmp_path / "full", rows)
    result = score(tmp_path / "full", tasks)
    assert result["field"]["false_done"] == 32
    assert result["repair"]["false_done"] == 24
    write(tmp_path / "partial", rows[:-1])
    with pytest.raises(ValueError):
        score(tmp_path / "partial", tasks)
