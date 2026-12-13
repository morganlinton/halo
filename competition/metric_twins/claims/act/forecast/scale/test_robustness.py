import json

import pytest

from .robustness import POLICIES, ROOT, SEEDS, summarize, transfer


def test_review_stress_matches_saved_policies_and_report():
    report = summarize()
    rows = report["counts"]
    saved = json.loads((ROOT / "results/thresholds.json").read_text())
    note = (ROOT / "ROBUSTNESS.md").read_text()
    gains = [v["recover"][0] - v["either"][0] for k, v in rows.items() if k.startswith("omit_family_")]
    assert len(gains) == 5 and (min(gains), max(gains)) == (198, 263)
    assert len({p for pairs in report["wrong_pairs"].values() for p in pairs}) == 1
    for arm in ("plain1", "plain2", "plan1", "compare1", "compare2"):
        for seed in SEEDS:
            policies = rows[f"{arm}/{seed}"]
            assert policies["recover"][0] > policies["either"][0]
            assert policies["recover"][1] == policies["either"][1]
    for seed in SEEDS:
        ref = saved[str(seed)]["1"]
        assert rows[f"plan1/{seed}"]["either"] == [
            ref[k] for k in ("verified", "wrong", "withheld_or_timeout", "whole_pair")
        ]
    for policy in POLICIES:
        groups = [rows[f"plan1/{s}"][policy] for s in SEEDS] + [rows["plan1"][policy]]
        cells = ["/".join(map(str, values[:3])) for values in groups]
        assert " | ".join([*cells, str(groups[-1][3])]) + " |" in note
    assert report["short_transfer"]["3"] == report["short_transfer"]["4"]
    for policy in ("either", "recover", "strict"):
        assert "/".join(map(str, report["short_transfer"]["4"][policy])) in note


def test_censored_transfer_is_never_a_full_score():
    with pytest.raises(ValueError, match="Incomplete"):
        transfer(7)
