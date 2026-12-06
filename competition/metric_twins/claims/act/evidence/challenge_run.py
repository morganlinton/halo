"""Score the frozen adapters on reversed requirements without further training."""

import sys
from pathlib import Path

from ..run import decoder, load_base, rollout
from .challenge import sessions
from .practice import ARMS, SEEDS
from .run import digest
from .world import ROOT


def run(out, study):
    from peft import PeftModel  # noqa: PLC0415

    tok, model = load_base()
    for name in ["base", *(f"{arm}-{seed}" for seed in SEEDS for arm in ARMS)]:
        if name != "base":
            weights = study / name
            expected = (ROOT / "results" / name / "weights.sha256").read_text().strip()
            if digest(weights / "adapter_model.safetensors") != expected:
                raise ValueError("Unexpected adapter")
            if isinstance(model, PeftModel):
                model.load_adapter(str(weights), adapter_name=name)
            else:
                model = PeftModel.from_pretrained(model, str(weights), adapter_name=name)
            model.set_adapter(name)
        path = out / (name + ".jsonl")
        rollout(path, decoder(tok, model, None), states=sessions())
        path.with_suffix(".complete").write_text(digest(path) + "\n")
        print(name, "complete", flush=True)  # noqa: T201


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
