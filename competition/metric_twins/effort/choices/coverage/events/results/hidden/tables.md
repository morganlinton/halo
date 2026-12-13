# Does hiding the requested goal help?

We froze eight fresh workflows at 93241f94 after inspecting the first training seed. Each condition uses the same four practice examples. Hidden omits the requested goal throughout and reuses the label for both questions. This cuts model calls from 128 to 64. Named counts labels at each use, so each hidden label counts twice. Compare within this table because the workflows and wording differ from the first experiment.

| Weights | Goal | Exact /8 | Coverage /8 | False complete /16 | False missing /16 | Fields /128 | Named /128 |
|---|---|---:|---:|---:|---:|---:|---:|
| base | visible | 0 | 0 | 6 | 6 | 85 | 64 |
| base | hidden | 2 | 6 | 1 | 2 | 114 | 106 |
| event-41 | visible | 0 | 1 | 9 | 4 | 79 | 70 |
| event-41 | hidden | 3 | 5 | 6 | 0 | 111 | 102 |
| event-42 | visible | 2 | 5 | 5 | 0 | 115 | 110 |
| event-42 | hidden | 3 | 5 | 3 | 0 | 118 | 112 |
| event-43 | visible | 0 | 3 | 11 | 0 | 98 | 92 |
| event-43 | hidden | 2 | 5 | 5 | 0 | 112 | 106 |

On the original twelve workflows, the counts of changed meanings out of 96 were 26, 31, 57, 51 in the model order above.
