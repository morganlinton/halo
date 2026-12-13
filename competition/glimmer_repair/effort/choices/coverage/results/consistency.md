# Which pairs survive every run?

We added this check after the first study. Each cell counts distinct pairs. Every trained seed must solve the same pair in both presentations. Original Glimmer ran once per prompt. Both requires success with and without worked examples. Exact requires the right sources throughout both prompts.

## Record changes out of 36

| Method | Plain | Examples | Both | Exact |
|---|---:|---:|---:|---:|
| base-direct | 6 | 6 | 6 | — |
| base-witness | 0 | 6 | 0 | — |
| base-sources | 0 | 6 | 0 | 0 |
| direct | 0 | 0 | 0 | — |
| witness | 5 | 5 | 4 | — |
| sources | 19 | 22 | 14 | 9 |
| paired | 9 | 19 | 9 | 3 |
| shuffled | 18 | 24 | 17 | 8 |

How much could invalid formatting explain? Even granting original Glimmer every invalid source answer while keeping its valid answers fixed, it could solve at most 21 pairs without examples and 23 with them. These are hypothetical bounds. A different prompt could also change valid answers.

## Question changes out of 16

| Method | Plain | Examples | Both | Exact |
|---|---:|---:|---:|---:|
| base-direct | 2 | 5 | 2 | — |
| base-witness | 0 | 4 | 0 | — |
| base-sources | 1 | 5 | 1 | 0 |
| direct | 0 | 2 | 0 | — |
| witness | 2 | 5 | 2 | — |
| sources | 4 | 5 | 2 | 0 |
| paired | 2 | 5 | 2 | 0 |
| shuffled | 4 | 9 | 3 | 0 |

How much could invalid formatting explain? Even granting original Glimmer every invalid source answer while keeping its valid answers fixed, it could solve at most 9 pairs without examples and 5 with them. These are hypothetical bounds. A different prompt could also change valid answers.
