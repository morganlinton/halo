from concurrent.futures import ThreadPoolExecutor

from .depth import PATTERNS, batch, history, reference_sql


def test_depth(tmp_path):
    assert len(PATTERNS) == 38759
    assert history(0) == history(0)
    jobs = [(0, reference_sql("split", 0)), (0, "SELECT 1")]
    with ThreadPoolExecutor(max_workers=2) as pool:
        good, bad = batch(tmp_path, "split", [0, 14, 1000, 38758], jobs, pool)
    assert good[1] is None
    assert bad[1]["index"] == 0
