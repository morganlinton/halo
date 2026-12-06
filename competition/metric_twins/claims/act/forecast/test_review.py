from .review import review


def test_middle_marker_distinguishes_global_and_prefix():
    def both(xs):
        return [(x.removeprefix("LOG/"),) * 2 for x in xs]

    # A leading marker passes, then the boundary probe exposes the missing global removal.
    assert review("x.replace('LOG/', '')", "LOG/file", True, False, both)[0] == 1
    assert review("x.removeprefix('LOG/')", "LOG/file", True, False, both)[0] == 3


def test_literals_reach_unseen_context_and_missing_evidence_abstains():
    def both(xs):
        assert len(xs) == len(set(xs))
        return [(x, x) for x in xs]

    plan = "x.replace('LOG/', '')"
    assert review(plan, "file", True, False, both)[0] == 2
    assert review(plan, "file", False, False, both) == (0, 0)
    assert review(None, "file", True, False, both) == (0, 0)


def test_overlap_exposes_a_second_deletion_pass():
    def twice(xs):
        return [(x.replace("LOG/", "").replace("LOG/", ""),) * 2 for x in xs]

    plan = "x.replace('LOG/', '')"
    assert review(plan, "LOG/file", True, False, twice)[0] == 3
    assert review(plan, "LOG/file", True, False, twice, follow=True)[0] == 3
    assert (
        review(plan, "LOG/file", True, False, lambda xs: [(x.replace("LOG/", ""),) * 2 for x in xs], follow=True)[0]
        == 4
    )
