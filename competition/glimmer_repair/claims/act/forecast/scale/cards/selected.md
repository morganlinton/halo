---
license: apache-2.0
base_model: meta-models/Muse-Glimmer-30B
library_name: peft
tags:
- halo
- text-generation
- lora
- code
---

# When should a coding agent say “done”?

I trained three LoRA adapters for [Meta Muse Glimmer 30B](https://huggingface.co/meta-models/Muse-Glimmer-30B/tree/1297fd7dfeac4598948a5d15886968435c81c2b7) with Halo for the White Circle Halo Competition. I wanted to know whether predicting what a Python function should do before editing it would help an agent catch its own mistakes.

**Training the writer failed my safety test.** Across three seeds, the prediction writers made 384 more wrong completion claims than ordinary LoRA. I wouldn’t rely on these models alone to approve a real code change.

[Interactive writeup](https://huggingface.co/spaces/morganlinton/when-should-a-coding-agent-say-done) · [Training and evaluation code](https://github.com/morganlinton/halo/tree/codex/glimmer-repair/competition/glimmer_repair/claims/act/forecast/scale) · [Decision records](https://huggingface.co/datasets/morganlinton/glimmer-repair-decisions)

## Which adapter should I load?

| Directory | Training seed | Role in the fixed-writer replay | Pairs solved as writer |
| --- | ---: | --- | ---: |
| Repository root | 503 | Selected writer | 40 / 179 |
| reviewers/plan1-547 | 547 | First reviewer | 167 / 179 |
| reviewers/plan1-593 | 593 | Second reviewer | 139 / 179 |

I selected seed 503 on development data before scoring the held-out pairs. Original Glimmer solved 0 of 179 pairs because it exhausted its seven actions on every case. Ordinary LoRA at seed 503 solved 148. The test requires both requests in a pair to work on four installations each. The selected writer reported success incorrectly on 443 of its 1,432 attempts.

All three adapters learned the same task. To use one as a reviewer, I gave it only the opening prompt and compared its predicted behavior to an independent prediction. It never saw the proposed patch or the test grade. Load one adapter at a time on the pinned base model. The review and retry logic runs separately.

## Download and verify

With huggingface_hub installed, run this in Python 3.12 to download the three adapters and check the weight files.

```python
import hashlib
from pathlib import Path
from huggingface_hub import snapshot_download

root = Path(snapshot_download("morganlinton/muse-glimmer-30b-code-repair"))
for folder in (root, root / "reviewers/plan1-547", root / "reviewers/plan1-593"):
    with (folder / "adapter_model.safetensors").open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    expected = (folder / "weights.sha256").read_text().strip()
    if digest != expected:
        raise ValueError(f"Weight digest mismatch in {folder.name}")
    print(folder.name, digest)
```

The Glimmer revision is `1297fd7dfeac4598948a5d15886968435c81c2b7`. The selected fit used one H200, 4,212 action examples, 1,594,163 formatted tokens, one epoch, 234 updates, LoRA rank 64 and alpha 128. The task used synthetic requests from Nebius Token Factory and a scripted teacher for target actions. The public decision records contain outcome codes only. They cannot substitute for the original training and test inputs.

## What changed under review?

For writer 503, guided review by original Glimmer and a scripted retry reduced wrong finishes from **443 to 39**. That change happened before the trained votes. Holding the resulting proposals fixed, a plain base reviewer released 383 correct and 7 wrong finishes. Accepting agreement from either trained reviewer released 1,004 correct and 1 wrong. The latter used two calls. Missing base predictions explain 532 of the 621 additional correct releases.

In a retrospective replay rotating all three writers, requiring one trained vote reduced wrong finishes from **124 to 2**. It also withheld 118 correct repairs. Of 4,296 attempts, 3,324 were correct, 2 were wrong and 970 were unresolved. On two new sets, 32 of 299 approvals and 2 of 195 were wrong. The method only covers a restricted simulator. A separate science check fell from 32 to 30 correct out of 32.

Reloading the saved writer reproduced the original actions. An independent refit solved 0 of 179 pairs. Two deterministic refits matched each other but did not recover the selected weights. All three paired evaluations used inference seed 41, with the longest taking 2,500 seconds. Evaluation across three distinct GPU seeds and a 30-minute run remain unverified.

Team lead: @morganlinton

[Training](https://huggingface.co/datasets/morganlinton/glimmer-code-repair-training) · [Evaluation](https://huggingface.co/datasets/morganlinton/glimmer-code-repair-evaluation)
