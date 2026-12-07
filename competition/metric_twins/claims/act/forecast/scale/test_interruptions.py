import json

from .interruptions import RESULTS, SEEDS, summarize


def test_incremental_recoveries_and_shared_error():
    report = summarize()
    failures = json.loads((RESULTS / "risk.json").read_text())["failures"]
    for seed, gain, left, dev in zip(SEEDS, (234, 11, 45), (69, 4, 2), (0, 4, 3), strict=True):
        row = report[f"final/{seed}"]
        errors = sorted(f["key"] for f in failures if f["seed"] == seed)
        assert row["fallback_errors"] == errors
        assert all(wrong == len(errors) for _, wrong, _ in row["counts"][:-1])
        assert row["counts"][-1] == [gain, 0, left]
        assert report[f"dev/{seed}"]["counts"][-1] == [dev, 0, 0]
    assert report["if_all_censored_time_out"]["counts"] == [59, 0, 15]
