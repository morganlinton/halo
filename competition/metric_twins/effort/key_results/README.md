# Did the new practice make Glimmer more consistent?

No. The earlier ordinary recipe remains the leading candidate under the rule fixed before inference. We retain its first scheduled seed, 41. This is a development decision. The reserved quiz remains unused.

## Same questions, same databases

Each seed gets up to 16 points. One point requires both questions, both phrasings and all four logs. The total counts 48 repeated opportunities. The intersection counts the exact same pairs solved across all three seeds, out of 16. The rightmost columns add field descriptions to both phrasings in an exploratory follow-up.

| Training | Seeds 41, 42, 43 | Total | Intersection | With descriptions | Total | Intersection |
|---|---|---:|---:|---|---:|---:|
| Earlier regular | 14, 12, 10 | 36 | 10 | 16, 16, 12 | 44 | 12 |
| Earlier twins | 12, 16, 6 | 34 | 6 | 12, 16, 14 | 42 | 12 |
| New regular | 8, 12, 12 | 32 | 8 | 12, 12, 12 | 36 | 8 |
| New twins | 8, 10, 6 | 24 | 6 | 14, 16, 8 | 38 | 7 |

Original Glimmer scored 4 of 16 without descriptions and 1 of 16 with them. Its 72 repeated outputs matched the earlier baseline exactly. The [primary report](report.json) records misses, regressions and every original score. The [follow-up](fields.json) records the same pairs gained and lost when descriptions were supplied.

## What changed

We replaced 12 repeated practice pairs with examples about issues and build environments. Both training methods still saw the same 192 answers. Across seeds, ordinary training gained two robust pairs and lost six. Paired training gained two and lost twelve. The new mix also used slightly fewer tokens. This experiment tests that particular replacement. It cannot establish that all identifier practice hurts.

The mistaken column persisted. In original-wording answers from the new twin runs, changing a counted verdict key to the issue ID fixed 9, 4 and 9 queries respectively in a diagnostic replay. Those edits never count as model successes. In the last twin run, four more queries failed to run. Field definitions explicitly explain what the IDs represent. That is useful guidance an analyst could receive from a data dictionary.

These scores describe a small, related set of development questions. The field-description follow-up was motivated by the first seed. Any release claim needs fresh evidence. No real coding agent is ranked here.

## Evidence

The [protocol and replay commands](../KEY_EXPERIMENT.md) describe the pinned inputs. The [main H200 job](https://huggingface.co/jobs/morganlinton/6b1197b59a452457e185ebd4) used revision `225c4707` and the [field check](https://huggingface.co/jobs/morganlinton/6b11a37a9a452457e185f8ee) used the same weights. Both jobs were private. The predictions, training step logs, weight hashes and scoring code are included for independent replay.
