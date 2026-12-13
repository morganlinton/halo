import json

from competition.glimmer_repair.claims.act.forecast.boundaries.catalog import ROOT, build, select_route, verify
from competition.glimmer_repair.claims.act.forecast.boundaries.mine import allowed


def test_agreement_on_control_cannot_identify_route():
    common = ["int", "1"]
    changed = ["raises", "TypeError"]
    assert select_route([common], [[common], [common]], 1) is None
    outputs = [[common, changed], [common, common]]
    assert select_route([common, changed], outputs, 1) == (0, 1)
    assert select_route([common, changed], outputs[::-1], 1) == (1, 1)
    assert select_route([common, ["int", "2"]], outputs, 0) is None


def test_frozen_boundaries():
    refs = json.loads((ROOT / "references.json").read_text())
    tickets = build(ROOT / "observations", refs)
    assert tickets == json.loads((ROOT / "tickets.json").read_text())
    assert len({t["id"] for t in tickets}) == len(tickets)
    result = verify(tickets)
    assert result["keep"] == result["switch"] == 4 * len(tickets)


def test_public_reference_filter():
    assert allowed("https://docs.python.org/3/library/pathlib.html?highlight=path")
    assert not allowed("https://docs.python.org/3/?session=example")
    assert not allowed("https://someone@docs.python.org/3/")
    assert not allowed("https://github.com/unrelated/project/issues/1")
