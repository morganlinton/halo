# Does wording change Glimmer's answer on identical receipts?

Use the four question patterns from the third quiz on eight new month-and-product cases in its charge-postings layout. Every model receives all four phrasings for both the item-only and whole-purchase totals. Every answer runs on the same four read-only database files. The mixed and cutoff databases distinguish the meanings. The other two have equal answers by design.

The primary comparison counts cases out of eight where both meanings are correct on all four phrasings and all four databases. Also report whole-purchase accuracy for each phrasing and cases that switch between right and wrong when rephrased. Compare original Glimmer with the regular and twin adapters trained on reviewed wording at each of seeds 41, 42 and 43. Keep every repeat. All use the established single-turn prompt, greedy decoding, inference seed 41 and a 256-token limit. The four patterns were chosen after observing the third quiz. This diagnostic covers one known layout and one business distinction.

From the checkout root in the Halo Hopper image, with all six reviewed-wording adapters under the supplied directory and fresh quiz and output paths, run:

```bash
bash competition/glimmer_repair/wording_control/run.sh /tmp/fixed-quiz /path/to/adapters /tmp/fixed-results
```

## Results

Each of the eight cases had four equivalent whole-purchase questions. Original Glimmer answered 7 of 32 correctly. Regular training scored 20, 21 and 22. Twins scored 9, 14 and 22. No model answered every phrasing correctly for even one whole-purchase case. All seven missed the bottom-line phrasing on every case.

| Model | Both meanings right every way / 8 | Item only right every way / 8 | Both meanings right on one phrasing / 32 | Bottom-line figures / 8 | Paid at the till / 8 | Highlight every charge / 8 | Cross out sales / 8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original Glimmer | 0 | 5 | 7 | 0 | 1 | 0 | 6 |
| Regular, seed 41 | 0 | 0 | 12 | 0 | 8 | 4 | 8 |
| Twins, seed 41 | 0 | 7 | 9 | 0 | 0 | 1 | 8 |
| Regular, seed 42 | 0 | 0 | 10 | 0 | 8 | 5 | 8 |
| Twins, seed 42 | 0 | 5 | 11 | 0 | 8 | 6 | 0 |
| Regular, seed 43 | 0 | 6 | 21 | 0 | 8 | 6 | 8 |
| Twins, seed 43 | 0 | 4 | 18 | 0 | 8 | 6 | 8 |

The last four columns count whole-purchase answers. All scores require passing every fixture. For the July 2160 caliper case on the mixed database, the whole receipts totaled $600.90 and the calipers alone cost $239.47. Original Glimmer gave $239.47 for the bottom-line wording and $600.90 for the cross-out wording. In all eight bottom-line cases, its SQL returned exactly the item-only total on every fixture.

The [H200 job](https://huggingface.co/jobs/morganlinton/6b10dc4c219d723235d59f26) ran for 19 minutes 37 seconds. The [raw queries and detailed scores](results/) cover all 448 responses. A second native Linux run with SQLite 3.45.1 reproduced all seven reports. Keep the SQLite version pinned for comparisons. For example, on macOS with SQLite 3.53.1, one original-model spindle query passed that had exceeded the query limit in the Halo image.
