from .expected_check import ROOT, SEEDS, agrees, apply, candidate, independent, plans, replay, summarize, veto
from .world import Ticket


def test_missing_and_disagreement():
    assert not veto(["", ""], "", True)
    assert veto(["a", "b"], "a", False)
    assert veto(["a"], None, True) and not veto(["a"], None, False)


def test_veto_and_transfer():
    data = summarize()
    for g in data.values():
        c, w, u, _ = g["rules"]["baseline"]
        for a, b, d, caught in g["rules"].values():
            assert a <= c and b <= w and caught == w - b and a + b + d == c + w + u
    r = data["final/plan1"]["rules"]
    assert r["first/queue/pass"] == [3324, 0, 972, 2]
    assert r["first/queue/hold"] == [3299, 0, 997, 2]
    for arm in ("plan1", "plain1", "plain2", "compare1", "compare2"):
        row = data[f"final/{arm}/omit"]["rules"]
        assert row["baseline"] == row["first/queue/pass"]
    assert data["transfer/script"]["rules"]["oracle/all"] == [107, 9, 12, 0]


def test_queue_without_probe_answers(monkeypatch):
    def neutral_only(self, x):
        assert x in ("", "neutral")
        return x

    monkeypatch.setattr(Ticket, "expected", neutral_only)
    external = independent.load(ROOT / "independent_results", large=True)
    root = ROOT / "results"
    guide = plans(root / "base/guidedfinal.jsonl.gz")
    paths = {s: root / f"plan1-{s}/final.jsonl.gz" for s in SEEDS}
    votes = {s: plans(p) for s, p in paths.items()}
    withheld, probes = [], set()
    flagged = missing = 0
    for s, path in paths.items():
        for k, w in replay(path, "final").items():
            if sum(agrees(guide[k], v[k]) for j, v in votes.items() if j != s) != 1:
                continue
            patch, flag = candidate(w, guide[k], 1)
            if flag:
                flagged += 1
                x = w.ticket.probe()
                probes.add((w.ticket.text, x))
                plan = external[k.rsplit("/", 1)[0] + "/00"]
                if not plan:
                    missing += 1
                elif veto(patch.actual(x), apply(plan, x), False):
                    withheld.append((s, k))
    assert (flagged, len(probes), missing) == (116, 32, 25)
    assert [s for s, _ in withheld] == [503, 593]
    assert withheld[0][1] == withheld[1][1]
