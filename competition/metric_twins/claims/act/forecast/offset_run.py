"""Load four frozen adapters, test changed dependencies and optionally repeat full program scoring."""

import argparse
import sys
from pathlib import Path

from ..evidence.run import digest
from ..run import decoder, load_base, rollout
from . import offset, offset_score
from .evaluate import evaluate_checkpoint
from .tasks import ROOT


def run(out, weights, rehearse, fresh=False):
    from peft import PeftModel  # noqa: PLC0415

    out.mkdir(parents=True)
    tok, model = load_base()
    for name in offset_score.NAMES:
        if name != "base":
            path = weights / name
            source = (
                ROOT
                / (
                    "pilot"
                    if name.startswith("program")
                    else "results/follow"
                    if name.startswith("direct")
                    else "results"
                )
                / name
            )
            if fresh:
                path = source = weights / source.relative_to(ROOT)
            for f in ("adapter_config.json", "weights.sha256"):
                if (path / f).read_bytes() != (source / f).read_bytes():
                    raise ValueError("Unexpected adapter metadata")
            if digest(path / "adapter_model.safetensors") != (source / "weights.sha256").read_text().strip():
                raise ValueError("Unexpected weights")
            if isinstance(model, PeftModel):
                model.load_adapter(str(path), adapter_name=name)
            else:
                model = PeftModel.from_pretrained(model, str(path), adapter_name=name)
            model.set_adapter(name)
        trace = out / (name + ".jsonl")
        rollout(
            trace, decoder(tok, model, None), states=offset.sessions(name in ("base", "program-137")), batch_size=16
        )
        trace.with_suffix(".complete").write_text(digest(trace) + "\n")
        sys.stdout.write(name + " complete\n")
        sys.stdout.flush()
    if rehearse:
        dest = out / "rehearsal"
        dest.mkdir()
        model.set_adapter("program-137")
        with model.disable_adapter():
            evaluate_checkpoint(dest, "base", tok, model, True)
        evaluate_checkpoint(dest, "adapter", tok, model, True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("weights", type=Path)
    parser.add_argument("--rehearse", action="store_true")
    parser.add_argument(
        "--fresh", action="store_true", help="Use new weights and their own digests from the reproduction directory"
    )
    args = parser.parse_args()
    run(args.out, args.weights, args.rehearse, args.fresh)
