# All runs on 48 workflows

Every model saw the same hidden prompts. Visible means the earlier adapters saw the requested goal during training only. Hidden removes that goal. Reversed also swaps the event order in the second copy of each practice example.

Exact requires all labels under both orders. Coverage requires all four roster decisions. Extra and lost count exact workflows gained and lost against original Glimmer. False complete and false missing each have 96 opportunities. Swaps counts fields whose predicted meaning changed when we reversed the candidate order. Lower is better for the last three columns.

| Model | Exact /48 | Extra | Lost | Coverage /48 | Labels /384 | False complete | False missing | Swaps /192 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| base | 9 | 0 | 0 | 23 | 290 | 22 | 18 | 70 |
| visible-41 | 5 | 2 | 6 | 19 | 278 | 35 | 12 | 81 |
| hidden-41 | 8 | 5 | 6 | 21 | 300 | 33 | 10 | 62 |
| reversed-41 | 15 | 10 | 4 | 27 | 318 | 33 | 2 | 34 |
| visible-42 | 26 | 18 | 1 | 34 | 340 | 22 | 3 | 26 |
| hidden-42 | 0 | 0 | 9 | 4 | 190 | 40 | 44 | 158 |
| reversed-42 | 21 | 13 | 1 | 30 | 327 | 35 | 2 | 22 |
| visible-43 | 17 | 12 | 4 | 26 | 318 | 20 | 14 | 39 |
| hidden-43 | 11 | 8 | 6 | 28 | 313 | 26 | 4 | 48 |
| reversed-43 | 5 | 3 | 7 | 21 | 281 | 39 | 7 | 61 |

## Paired differences

We resampled 48 whole workflows with replacement 10,000 times, keeping all seeds and both orders together. The interval spans the empirical 2.5th and 97.5th percentiles of the mean change in exact workflows out of 48. It describes sensitivity to this quiz mix. It does not account for new training seeds or establish performance on real logs. Shared counts the same exact workflows solved in all three seeds.

| Training | Mean change | Interval | Shared | Advance rule |
|---|---:|---|---:|---|
| visible | +7.00 | +1.67 to +12.33 | 4 | control |
| hidden | -2.67 | -8.00 to +2.67 | 0 | fail |
| reversed | +4.67 | -0.67 to +10.00 | 4 | fail |

## Correct under both orders

After the original baseline, we counted fields classified correctly in both orders, one order or neither. A stable answer can still be wrong. Each row covers 192 fields.

| Model | Both | One | Neither |
|---|---:|---:|---:|
| base | 112 | 66 | 14 |
| visible-41 | 107 | 64 | 21 |
| hidden-41 | 122 | 56 | 14 |
| reversed-41 | 149 | 20 | 23 |
| visible-42 | 159 | 22 | 11 |
| hidden-42 | 33 | 124 | 35 |
| reversed-42 | 156 | 15 | 21 |
| visible-43 | 146 | 26 | 20 |
| hidden-43 | 137 | 39 | 16 |
| reversed-43 | 121 | 39 | 32 |

## Which fields hide missing evidence?

After seeing two seeds, we separated errors by field type. The first three columns count correct labels. The last three partition false complete reports by which incorrectly accepted sources supplied missing IDs. Other measures only the other event. Neither measures neither event. Mixed means both types contributed. In this generator an unrelated field covers the whole roster, so accepting it is especially costly. Real logs may have different coverage.

| Model | Single event /256 | Both /64 | Neither /64 | Other only | Neither only | Mixed |
|---|---:|---:|---:|---:|---:|---:|
| base | 174 | 64 | 52 | 14 | 6 | 2 |
| visible-41 | 195 | 58 | 25 | 13 | 21 | 1 |
| hidden-41 | 199 | 64 | 37 | 13 | 15 | 5 |
| reversed-41 | 228 | 64 | 26 | 6 | 23 | 4 |
| visible-42 | 232 | 64 | 44 | 7 | 13 | 2 |
| hidden-42 | 134 | 56 | 0 | 8 | 16 | 16 |
| reversed-42 | 231 | 64 | 32 | 5 | 29 | 1 |
| visible-43 | 233 | 46 | 39 | 6 | 13 | 1 |
| hidden-43 | 216 | 63 | 34 | 7 | 18 | 1 |
| reversed-43 | 212 | 63 | 6 | 9 | 28 | 2 |

## Training budgets

| Run | Attended tokens | Supervised tokens |
|---|---:|---:|
| visible-41 | 18366 | 1008 |
| hidden-41 | 17450 | 1008 |
| reversed-41 | 17450 | 1008 |
| visible-42 | 18366 | 1008 |
| hidden-42 | 17450 | 1008 |
| reversed-42 | 17450 | 1008 |
| visible-43 | 18366 | 1008 |
| hidden-43 | 17450 | 1008 |
| reversed-43 | 17450 | 1008 |
