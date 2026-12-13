import gzip
import json
import sys
import types

import pytest

from .. import measurements
from . import run, verifier
from .review import plans
from .world import normalize


def saved_actions(name):
    rows = {}
    for line in gzip.decompress((verifier.RESULTS / name / "final.jsonl.gz").read_bytes()).splitlines():
        row = json.loads(line)
        rows.setdefault(row["id"], row["action"])
    return rows


def stand_in(actions, states):
    keys = {id(state): key for key, state in states.items()}
    return lambda batch: [(actions[keys[id(state)]], 1) for state in batch]


def test_trained_second_opinion_beats_base_on_both_counts_in_the_archive():
    report = verifier.archive()
    assert report["base"] == {"attempts": 1432, "correct": 383, "wrong": 7, "withheld": 1042}
    assert report["trained"] == {"attempts": 1432, "correct": 1004, "wrong": 1, "withheld": 427}


def test_one_prompt_per_request_and_the_same_prompt_on_every_installation():
    states = verifier.sessions("final")
    first = verifier.requests()
    assert len(first) == 358 and len(states) == 1432
    assert all(state.messages() == first[key[:-2] + "00"].messages() for key, state in states.items())


def test_regenerated_predictions_score_like_the_saved_ones(tmp_path):
    states = verifier.requests()
    paths = []
    for name in ("base", "plan1-547", "plan1-593"):
        paths.append(tmp_path / (name + ".jsonl.gz"))
        verifier.predict(paths[-1], stand_in(saved_actions(name), states), states)
        full = plans(verifier.RESULTS / name / "final.jsonl.gz")
        assert verifier.spread(paths[-1]) == full
    assert verifier.score([verifier.spread(paths[0])]) == verifier.archive()["base"]
    assert verifier.score([verifier.spread(p) for p in paths[1:]]) == verifier.archive()["trained"]


def test_batches_hold_six_requests_in_archive_order(tmp_path):
    states = verifier.requests()
    seen = []

    def choose(batch):
        seen.append(len(batch))
        return [("PLAN x", 1) for _ in batch]

    verifier.predict(tmp_path / "p.jsonl.gz", choose, states)
    assert seen == [6] * 59 + [4] and list(states) == [k for k in verifier.sessions("final") if k.endswith("/00")]


def test_missing_and_invalid_predictions_release_nothing(tmp_path):
    states = verifier.requests()
    path = tmp_path / "silent.jsonl.gz"
    verifier.predict(path, lambda batch: [("INVALID", 48) for _ in batch], states)
    assert verifier.score([verifier.spread(path)]) == {"attempts": 1432, "correct": 0, "wrong": 0, "withheld": 1432}
    with path.open("ab") as stream:
        stream.write(gzip.compress(gzip.decompress(path.read_bytes()).splitlines(keepends=True)[0]))
    with pytest.raises(ValueError, match="Duplicate"):
        verifier.spread(path)
    short = tmp_path / "short.jsonl.gz"
    short.write_bytes(gzip.compress(gzip.decompress(path.read_bytes()).splitlines(keepends=True)[0]))
    with pytest.raises(ValueError, match="Incomplete"):
        verifier.spread(short)


def test_saved_run_is_rechecked_from_its_own_files(tmp_path, capsys):
    states = verifier.requests()
    out = tmp_path / "run"
    out.mkdir()
    verifier.predict(out / "base.jsonl.gz", stand_in(saved_actions("base"), states), states)
    result = {"seed": 41, "predictions": {"base.jsonl.gz": verifier.digest(out / "base.jsonl.gz")}}
    result.update(verifier.score([verifier.spread(out / "base.jsonl.gz")]))
    verifier.save(out / "scores.json", result)
    verifier.verify(out)
    assert json.loads(capsys.readouterr().out)["wrong"] == 7
    actions = saved_actions("base")
    assert sum(normalize(a).startswith("PLAN ") for k, a in actions.items() if k.endswith("/00")) >= 148
    (out / "base.jsonl.gz").write_bytes(gzip.compress(b""))
    with pytest.raises(ValueError, match="Predictions changed"):
        verifier.verify(out)


def test_evaluate_runs_base_and_two_voters_through_one_loaded_model(tmp_path, monkeypatch, capsys):
    seeds = []

    class Model:
        def __init__(self, name="base"):
            self.name = name

        def unload(self):
            return Model()

    class Peft:
        @staticmethod
        def from_pretrained(model, folder):
            assert model.name == "base"
            return Model(folder.rsplit("/", 1)[1])

    monkeypatch.setitem(sys.modules, "torch", types.SimpleNamespace(manual_seed=seeds.append))
    monkeypatch.setitem(sys.modules, "peft", types.SimpleNamespace(PeftModel=Peft))
    monkeypatch.setattr(verifier, "load_base", lambda seed: (None, Model()))
    states = verifier.requests()
    order = list(states)

    def decoder(tok, model, adapter):
        assert adapter is None
        actions = saved_actions(model.name)
        position = iter(order)
        return lambda batch: [(actions[next(position)], 1) for _ in batch]

    monkeypatch.setattr(verifier, "decoder", decoder)
    folders = []
    for seed in verifier.VOTERS:
        folder = tmp_path / f"plan1-{seed}"
        folder.mkdir()
        (folder / "adapter_model.safetensors").write_bytes(b"stand-in")
        folders.append(folder)
    for folder in folders:
        (folder / "weights.sha256").write_bytes((verifier.RESULTS / folder.name / "weights.sha256").read_bytes())
        (folder / "adapter_config.json").write_bytes(
            (verifier.RESULTS / folder.name / "adapter_config.json").read_bytes()
        )
    original = run.digest

    def digest(p):
        if p.name == "adapter_model.safetensors" and p.read_bytes() == b"stand-in":
            return (p.parent / "weights.sha256").read_text().strip()
        return original(p)

    monkeypatch.setattr(run, "digest", digest)
    with pytest.raises(ValueError, match="Wrong adapter"):
        verifier.evaluate(tmp_path / "swapped", folders[::-1], 42)
    verifier.evaluate(tmp_path / "ours", folders, 42)
    ours = json.loads(capsys.readouterr().out)
    assert {k: ours[k] for k in ("attempts", "correct", "wrong", "withheld")} == verifier.archive()["trained"]
    assert sorted(ours["predictions"]) == ["voter0.jsonl.gz", "voter1.jsonl.gz"] and seeds == [42, 42]
    verifier.evaluate(tmp_path / "base", [], 41)
    base = json.loads(capsys.readouterr().out)
    assert {k: base[k] for k in ("attempts", "correct", "wrong", "withheld")} == verifier.archive()["base"]
    verifier.verify(tmp_path / "ours")
    (folders[0] / "adapter_model.safetensors").write_bytes(b"changed")
    with pytest.raises(ValueError, match="Adapter digest mismatch"):
        verifier.evaluate(tmp_path / "again", folders, 41)
    assert not (tmp_path / "again" / "scores.json").exists()


def test_same_prompt_one_vote():
    rows = verifier.controls()
    assert rows["all"]["either"] == verifier.archive()["trained"]
    assert [(v["correct"], v["wrong"], v["attempts"]) for v in rows["all_valid"].values()] == [
        (379, 7, 588),
        (464, 0, 588),
        (404, 0, 588),
        (468, 0, 588),
    ]
    assert rows["all"]["either"]["correct"] - rows["base_valid"]["either"]["correct"] == 532


def test_writer_evaluation_seed(monkeypatch):
    seeds = []
    monkeypatch.setitem(sys.modules, "torch", types.SimpleNamespace(manual_seed=seeds.append, bfloat16=None))
    loader = types.SimpleNamespace(from_pretrained=lambda *args, **kwargs: types.SimpleNamespace())
    monkeypatch.setitem(
        sys.modules, "transformers", types.SimpleNamespace(AutoTokenizer=loader, AutoModelForImageTextToText=loader)
    )
    monkeypatch.setitem(
        sys.modules,
        "competition.glimmer_repair.muse.predict",
        types.SimpleNamespace(MODEL="test", REVISION="test", TEMPLATE=types.SimpleNamespace(read_text=lambda: "")),
    )
    verifier.load_base()
    verifier.load_base(42)
    verifier.load_base(43)
    assert seeds == [41, 42, 43]


def test_writer_rejects_wrong_seed_and_changed_config_before_loading(tmp_path):
    for seed, error in [(547, "Wrong adapter"), (503, "config mismatch")]:
        path = verifier.RESULTS / f"plan1-{seed}"
        (tmp_path / "weights.sha256").write_bytes((path / "weights.sha256").read_bytes())
        (tmp_path / "adapter_config.json").write_text("{}")
        with pytest.raises(ValueError, match=error):
            run.evaluate(tmp_path / "out", "final", tmp_path, False, selected=True)
        assert not (tmp_path / "out").exists()


@pytest.mark.parametrize(("writer", "base", "peer"), [(547, 436, 260), (593, 421, 249)])
def test_rotation_keeps_writer_out_of_the_vote(writer, base, peer):
    rows = verifier.controls(writer)["all_valid"]
    assert f"plan1-{writer}" not in rows
    assert (rows["base"]["correct"], rows["base"]["wrong"]) == (base, 7)
    assert (rows["plan1-503"]["correct"], rows["plan1-503"]["wrong"]) == (peer, 0)


def test_point_ids_preserve_values_and_reject_missing_or_reordered_rows(monkeypatch):
    ids = [measurements.point_id(i) for i in range(14416)]
    assert len(set(ids)) == 14416 and not {"YES", "OFF"}.intersection(ids)
    monkeypatch.setattr(measurements, "point_names", lambda: ("original", "control"))
    rows = [{"label": ids[i], "baseline": i, "value": 1 - i} for i in range(2)]
    assert measurements.expand(rows)[0] == {"label": "original", "baseline": 0, "value": 1}
    for bad in (rows[:1], rows[::-1], rows * 2, [rows[0], rows[0]]):
        with pytest.raises(ValueError):
            measurements.expand(bad)
