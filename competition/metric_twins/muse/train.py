"""Build one spending config from Halo's pinned Glimmer recipe and train inside its image."""

import argparse
import subprocess
import sys
from pathlib import Path

import yaml

RECIPE = Path("examples/sft/muse_glimmer/muse-glimmer-30b-ultrachat-lora.yaml")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("arm", choices=["paired", "vanilla"])
    parser.add_argument("seed", type=int)
    parser.add_argument("data", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    config = yaml.safe_load(RECIPE.read_text())
    config.pop("test_size")
    config.update(
        dataset=[str((args.data / (args.arm + ".jsonl")).resolve())],
        output_dir=str(output),
        per_device_train_batch_size=1,
        max_length=1024,
        gradient_accumulation_steps=9 if args.arm == "paired" else 18,
        seed=args.seed,
        data_seed=args.seed,
        warmup_steps=1,
        eval_strategy="no",
        save_strategy="epoch",
        save_total_limit=1,
        dataloader_num_workers=0,
        train_on_completions_only=True,
        train_on_last_assistant_only=False,
        report_to="none",
        push_to_hub=False,
    )
    if args.smoke:
        config.update(max_steps=1, gradient_accumulation_steps=1, save_strategy="steps", save_steps=1)
    path = output.with_suffix(".yaml")
    path.write_text(yaml.safe_dump(config, sort_keys=False))
    subprocess.run([sys.executable, "-u", "scripts/training/sft.py", str(path)], check=True)


if __name__ == "__main__":
    main()
