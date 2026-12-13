---
base_model: meta-models/Muse-Glimmer-30B
library_name: peft
license: apache-2.0
language: [en]
tags: [halo, text-to-sql, lora]
---

# Muse Glimmer 30B

This LoRA adapter is for the White Circle Halo Competition, Meta post-training track. Morgan Linton used Halo to teach Glimmer to distinguish the cost of one product from the full value of purchases that included it. The adapter requires `meta-models/Muse-Glimmer-30B` at revision `1297fd7dfeac4598948a5d15886968435c81c2b7` and the Glimmer chat template in the competition code.

Halo used its Glimmer SFT recipe with rank 64, one epoch, eight updates and completion-only loss. Each of 72 conversations contained both questions and their verified SQL answers. The adapter uses seed 41, the first of three scheduled seeds. We chose this release convention after reviewing the comparison. The other paired checkpoints are reported in the project.

On the most recent quiz the original model solved 6 of 24 pairs. This adapter solved 8. For whole-purchase questions, the base solved 6 of 24 and this adapter solved 8. The two repeat adapters solved 13 and 14 full pairs. Regular training on the same reviewed wording solved 6, 15 and 13. Each pair had to pass four fixture databases per question. The evaluation covered English spending questions, two unseen SQLite layouts and four held-out question families. It did not measure confidence calibration.

To score a downloaded copy, run this command from the When should a coding agent say “done”? competition checkout in the pinned Halo Hopper image on an H200.

```bash
python3 -m competition.glimmer_repair.release.evaluate /tmp/glimmer-repair-eval --adapter /path/to/adapter
```

The private release rehearsal reproduced all 48 predictions for each model. The adapter answered 32 of 48 SQL questions correctly, compared with 29 for base Glimmer. Both scored 32/32 on a separate exact-label probe from AllenAI ARC-Easy validation at revision `210d026faf9955653af8916fad021475a3f00453`. This small sample has a ceiling effect.

Team lead: @morganlinton
