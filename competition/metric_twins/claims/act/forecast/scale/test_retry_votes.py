import json

from .retry_votes import ROOT, summarize


def test_replacement_rule_matches_log_and_independent_controls():
    ledger = (ROOT.parent / "COVERAGE.md").read_text()
    counts = json.loads((ROOT / "results/coverage.json").read_text())["groups"]
    final = summarize("final")
    for seed, rows in final.items():
        saved = counts["all" if seed == "pooled" else f"seed {seed}"]
        for rule, prefix, missing in (
            ("either", "", "withheld_or_timeout"),
            ("both", "both_", "unresolved"),
            ("either_with_timeouts", "extended_", "unresolved"),
        ):
            assert rows[rule] == [saved[prefix + k] for k in ("verified", "wrong", missing)]
        assert all(sum(row) == saved["attempts"] for row in rows.values())
    for rule in final["pooled"]:
        cells = ["/".join(map(str, final[s][rule])) for s in ("503", "547", "593", "pooled")]
        assert "| " + " | ".join(cells) + " |" in ledger
    for rule, row in summarize("dev")["pooled"].items():
        assert row == ([1128, 0, 24] if rule.endswith("_with_timeouts") else [1121, 0, 31])
