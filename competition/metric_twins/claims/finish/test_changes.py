import pytest

from .changes import decisions, transitions


def test_equal_totals_can_hide_new_bad_approvals():
    tasks = [{"id": i, "marks": m} for i, m in zip("abcd", ["PPF", "PPU", "PPP", "FUP"], strict=True)]
    result = transitions(tasks, ["DONE", "OPEN", "DONE", "DONE"], ["OPEN", "DONE", "OPEN", "INVALID"])
    assert result == {
        "failed": {"DONE_OPEN": ["a"], "DONE_INVALID": ["d"]},
        "unverified": {"OPEN_DONE": ["b"]},
        "supported": {"DONE_OPEN": ["c"]},
    }
    with pytest.raises(ValueError, match="Unmatched"):
        decisions(tasks, [{"id": "direct/a"}] * 4)


def test_both_training_seeds_must_match(tmp_path):
    from .replay import training_settings  # noqa: PLC0415

    config = tmp_path / "config.yaml"
    config.write_text("seed: 73\ndata_seed: 41\n")
    with pytest.raises(ValueError, match="training seed"):
        training_settings(tmp_path, 73)
    config.write_text("seed: 73\ndata_seed: 73\nlora_r: 64\n")
    assert training_settings(tmp_path, 73) == {"lora_r": 64}


def test_defer_invalid_or_contradictory_votes_and_count_all_tokens():
    from .agreement import evaluate  # noqa: PLC0415

    tasks = [{"id": "x", "marks": "PPP"}]

    def vote(text):
        return [{"id": "direct/x", "output": text, "tokens": 5, "found": True, "capped": False}]

    runs = [vote(t) for t in ("P P P DONE", "P U P DONE", "invalid")]
    assert evaluate(tasks, runs, 2) == {"bad": 0, "good": 0, "deferred_open": 0, "deferred_supported": 1, "tokens": 15}
    assert evaluate(tasks, runs, 1)["good"] == 1
    with pytest.raises(ValueError, match="Unmatched"):
        evaluate(tasks, [[]], 1)


def test_overview_renders_both_readers_and_links_every_panel():
    from pathlib import Path  # noqa: PLC0415

    from .overview import page  # noqa: PLC0415

    html = page(Path(__file__).parent / "results")
    assert "Accept either order" in html
    assert html.count("first requested") == 8
    assert all(f'href="{name}.html"' in html for name in ("scope", "field", "git", "repair"))
