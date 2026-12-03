# Does wording change Glimmer's answer on identical receipts?

Use the four question patterns from the third quiz on eight new month-and-product cases in its charge-postings layout. Every model receives all four phrasings for both the item-only and whole-purchase totals. Every answer runs on the same four read-only database files. The mixed and cutoff databases distinguish the meanings. The other two have equal answers by design.

The primary comparison counts cases out of eight where both meanings are correct on all four phrasings and all four databases. Also report whole-purchase accuracy for each phrasing and cases that switch between right and wrong when rephrased. Compare original Glimmer with the regular and twin adapters trained on reviewed wording at each of seeds 41, 42 and 43. Keep every repeat. All use the established single-turn prompt, greedy decoding, inference seed 41 and a 256-token limit. The four patterns were chosen after observing the third quiz. This diagnostic covers one known layout and one business distinction.

From the checkout root in the Halo Hopper image, with all six reviewed-wording adapters under the supplied directory and fresh quiz and output paths, run:

```bash
bash competition/metric_twins/wording_control/run.sh /tmp/fixed-quiz /path/to/adapters /tmp/fixed-results
```
