from .challenge import challenge, review


def test_probe_exposes_loss_of_preexisting_tildes():
    predict = "x.replace('A','B')"
    patches = ("x.replace('~','').replace('A','B')", predict)

    def run(x):
        return [x.replace("A", "~A"), x]

    assert challenge("AA", run("AA"), patches, predict) == "~"
    assert review(run, "AA", patches, predict) == {"single": True, "reverse": True, "challenge": False}
    good = ("x.replace('~A','A').replace('A','B')", predict)
    assert all(review(run, "AA", good, predict).values())
