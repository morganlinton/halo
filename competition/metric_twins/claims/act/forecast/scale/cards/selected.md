---
license: apache-2.0
base_model: meta-models/Muse-Glimmer-30B
library_name: peft
tags:
- halo
- text-generation
- lora
---

# Metric Twins · Predict before probing

Morgan Linton trained this LoRA adapter for the White Circle Halo Competition, Meta post-training track. It runs with Muse Glimmer 30B at revision `1297fd7dfeac4598948a5d15886968435c81c2b7`. Use the Halo entry's scale.run evaluator for the exact action protocol and decoding settings.

The model predicts a Python string transformation before seeing two installed helpers' outputs. It can probe, edit, check and stop. We selected the first prediction-only seed (503) on development. Halo trained it on one H200 using 4,212 action examples and 1,594,163 formatted tokens.

It solved 40 of 179 held-out request pairs, compared with zero for original Glimmer under the same short action protocol. Original Glimmer timed out throughout. Ordinary training at the same seed solved 148. The other prediction seeds solved 167 and 139. Seed 503 made 443 wrong completion claims across 1,432 installations. The public test can pass an incomplete repair.

Use this model to study verification in the restricted simulator. The experiment supplies two wrappers and a probe. A small direct-response science check fell from 32 to 30 of 32. Independent behavior checks remain necessary.


Prediction training failed the safety criterion. Across three seeds it added 384 wrong finishes compared with ordinary training. Review and scripted retry are separate retrospective experiments. Loading this adapter alone does not provide either safeguard. Repeated evaluation matched, but full retraining remains unverified.

Use the pinned [base model](https://huggingface.co/meta-models/Muse-Glimmer-30B/tree/1297fd7dfeac4598948a5d15886968435c81c2b7) and its Apache 2.0 license. Download this adapter directory and mount it at `/tmp/selected` for the entry comparison.

[Competition writeup and reproduction instructions](https://huggingface.co/spaces/morganlinton/metric-twins)
