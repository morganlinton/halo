---
license: apache-2.0
configs:
- config_name: default
  data_files:
  - split: validation
    path: dev.json
  - split: test
    path: final.json
---

# When should a coding agent say “done”?

I prepared these synthetic evaluation tickets for the White Circle Halo Competition. The development split contains 48 request pairs. The test split contains 179 pairs from five held-out operation families. The evaluator expands each pair to two requests and four installations. A whole pair requires all eight finishes. The competition entry supplies the simulator, independent equivalence checker, model scores, proposal sources and reproduction commands. Use the test split only after fixing the training procedure.

I license my contributions under Apache 2.0. Third-party materials retain their own terms. The requests are synthetic. The repository records the sources and generation process.

[Competition writeup and reproduction instructions](https://huggingface.co/spaces/morganlinton/when-should-a-coding-agent-say-done)

## Replication warning

The saved adapter replayed. With identical rows and normalized settings, an independent fit scored 0/179 whole pairs and 240/905/287 (correct/wrong/unresolved), versus 40/179 and 686/443/303 originally. Gradient norm differed at step 2 and loss at step 3. Two fits with deterministic attention matched all 234 logged losses, weights and actions on one H200 (154/179, 1305/101/26). Substituting that seed alone raised reviewed wrong finishes from 2 to 4. Correct means output behavior. Of 3,324 archived passes, 98 changed working code, including 97 attempts that needed no edit. Requiring both behavior and edit scope gives 3,226 correct, 100 wrong and 970 unresolved. On 576 fresh attempts the frozen rule scored 267/32/277 and the challenger 263/27/286. It blocked 15 wrong claims but added 10 and failed the locked family test (one-sided p = 0.36328125). With deterministic attention, prediction versus ordinary training solved 433 versus 289 of 537 archived pairs and made 310 versus 379 wrong claims. Two seeds made more errors. Formatted token counts were close but prediction had 52,665 unmasked tokens and 234 updates versus 48,090 and 245. On 384 attempts on new requests the original vote scored 193/2/189. Replacing all writers and votes with deterministic fits gave 174/7/203 and failed promotion. Extra review recovered 10 correct with no new errors there, but left both wrong claims. Five of 16 groups reused earlier behavior under character renaming. Excluding them after scoring gives 129/0/135 versus 119/5/140. I retained the original system. [Evidence](https://huggingface.co/datasets/morganlinton/glimmer-code-repair-evaluation/blob/main/Replication.md).

## Behavioral overlap

No archived direction matched a training function under character renaming. Two supplemental public-example pairs reuse an exact training function. Treat them as diagnostics. Filtering any training direction match under renaming removes two A pairs and four B pairs. The replacement still makes more errors on filtered B (five versus zero). See the post-score sensitivity table and rerun command in [Replication.md](Replication.md). All primary results keep their original denominators.

## Result index

[Download the full comparison table](results.tsv). Each row gives the short ID in the manifest, the original comparison name and both scores. The order matches the frozen comparison log at commit 1b37eac3. The offline audit verifies all 14,416 rows against the saved experiments.

[Writer and reviewer adapters](https://huggingface.co/morganlinton/muse-glimmer-30b-code-repair) · [Decision table](https://huggingface.co/datasets/morganlinton/glimmer-repair-decisions)

[Training](https://huggingface.co/datasets/morganlinton/glimmer-code-repair-training)
