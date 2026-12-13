"""One base load, one active adapter at a time, identical greedy decoding throughout."""

import argparse
import hashlib
from pathlib import Path

from ..run import decoder, load_base, rollout
from . import dependency, feedback


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("previous", type=Path)
    parser.add_argument("study", type=Path)
    parser.add_argument("--extra", action="store_true")
    parser.add_argument("--feedback-seeds", type=int, choices=range(4), default=0)
    parser.add_argument("--reuse", type=Path)
    args = parser.parse_args()
    from peft import PeftModel  # noqa: PLC0415

    tok, model = load_base()
    root = Path("competition/glimmer_repair/claims/act")
    arms = ["base", "previous", "ordinary-41", "recovery-41", "recovery-41-blind"]
    if args.extra:
        arms.extend(["ordinary-73", "recovery-73", "ordinary-107", "recovery-107"])
    factory = dependency.sessions
    if args.feedback_seeds:
        factory = feedback.sessions
        arms = ["base"]
        for seed in feedback.SEEDS[: args.feedback_seeds]:
            arms.extend([f"{a}-{seed}" for a in ("ordinary", "recovery", "feedback")] + [f"feedback-{seed}-blind"])
    if args.reuse:
        factory = feedback.sessions
        arms = ["base"] + [f"{a}-{s}" for s in feedback.SEEDS for a in ("feedback", "ordinary", "recovery")]
        (args.out / "transfer").mkdir()
    loaded = set()
    for arm in arms:
        name = arm.removesuffix("-blind")
        if name != "base":
            if name not in loaded:
                weights = args.previous if name == "previous" else args.study / name
                digest_path = (
                    root / "results/weights.sha256"
                    if name == "previous"
                    else root / "recover/results" / name / "weights.sha256"
                )
                if name.startswith("feedback-"):
                    weights = (args.reuse or args.out) / name
                    digest_path = (
                        root / "recover/results/feedback" / name if args.reuse else weights
                    ) / "weights.sha256"
                with (weights / "adapter_model.safetensors").open("rb") as f:
                    if hashlib.file_digest(f, "sha256").hexdigest() != digest_path.read_text().strip():
                        raise ValueError("Unexpected checkpoint")
                if loaded:
                    model.load_adapter(str(weights), adapter_name=name)
                else:
                    model = PeftModel.from_pretrained(model, str(weights), adapter_name=name)
                loaded.add(name)
            model.set_adapter(name)
        states = factory()
        for s in states.values():
            s.blind = arm.endswith("-blind")
            s.unprompted = bool(args.reuse)
        rollout(args.out / (arm + ".jsonl"), decoder(tok, model, None), states=states)
        (args.out / (arm + ".complete")).write_text("complete\n")
        if args.reuse and arm.startswith("feedback-"):
            rollout(args.out / "transfer" / (arm + ".jsonl"), decoder(tok, model, None), states=dependency.sessions())
            (args.out / "transfer" / (arm + ".complete")).write_text("complete\n")


if __name__ == "__main__":
    main()
