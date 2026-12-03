# Nebius wording pilot

On December 2, 2026, one Nebius Token Factory Playground request to `zai-org/GLM-5.4` produced six pairs of spending questions. The request used temperature 1 and a limit of 1,800 output tokens. Nebius received the [prompt](prompt.txt) with product and month placeholders. SQLite supplied the answers locally. The billing page had yet to post a charge when checked.

The [draft](nebius-draft.json) preserves the twelve questions. The [reviewed wording](reviewed.json) edits four. In pairs three and five the item question now asks explicitly for a monetary amount. The receipt wording in pairs one and five was edited for clarity. The review covered purchase date, total spending, and whether to include the other goods on a qualifying receipt.

From the checkout root, rebuild the practice data in two new directories.

```bash
python3 -m competition.metric_twins.spending_v2.data /tmp/metric-twins-v2
python3 -m competition.metric_twins.wording_pilot.pilot build /tmp/metric-twins-v2 competition/metric_twins/wording_pilot/reviewed.json /tmp/metric-twins-wording
```

The second command reads only training records and their fixtures. It exports 72 pairs with original wording in `balanced_original` and the same 72 pairs with reviewed wording in `balanced_new`. Each directory contains regular and paired training files. Both twins in a pair use the same SQL style. The builder checks each answer on all four fixtures, for 576 comparisons with the reference SQL.

In the first January 2070 practice case, covers account for $566.86 on the mixed receipts. The full value of those receipts is $827.28. On the coincidence fixture both answers are $3.10.

This pilot prepares data for a new experiment. The Glimmer scores from the earlier comparisons used the original practice sets. A new, independently worded quiz and a matched Glimmer training comparison are still needed to measure the effect.
