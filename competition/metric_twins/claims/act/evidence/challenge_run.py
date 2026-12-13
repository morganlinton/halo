"""Score the frozen adapters on reversed requirements without further training."""

import argparse
from pathlib import Path

from ..run import decoder, load_base, rollout
from .challenge import sessions
from .practice import ARMS, SEEDS
from .run import digest
from .world import ROOT


def run(out, study, fresh=False, infer=False):
    from peft import PeftModel  # noqa: PLC0415

    out.mkdir(parents=True, exist_ok=True)
    tok, model = load_base()
    for name in ["base", *(f"{arm}-{seed}" for seed in SEEDS for arm in ARMS)]:
        if name != "base":
            weights = study / name
            expected = ((weights if fresh else ROOT / "results" / name) / "weights.sha256").read_text().strip()
            if digest(weights / "adapter_model.safetensors") != expected:
                raise ValueError("Unexpected adapter")
            if isinstance(model, PeftModel):
                model.load_adapter(str(weights), adapter_name=name)
            else:
                model = PeftModel.from_pretrained(model, str(weights), adapter_name=name)
            model.set_adapter(name)
        path = out / (name + ".jsonl")
        if path.exists():
            raise FileExistsError(path)
        states = sessions()
        for state in states.values():
            state.omit_expected = infer
        rollout(path, decoder(tok, model, None), states=states)
        path.with_suffix(".complete").write_text(digest(path) + "\n")
        print(name, "complete", flush=True)  # noqa: T201


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("study", type=Path)
    parser.add_argument("--fresh", action="store_true", help="Verify against the new training run's own digests")
    parser.add_argument("--infer", action="store_true")
    args = parser.parse_args()
    run(args.out, args.study, args.fresh, args.infer)
