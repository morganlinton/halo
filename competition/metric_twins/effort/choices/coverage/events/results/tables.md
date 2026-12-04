# All comparisons

The event method did not pass the [advance rule](../README.md) frozen at 31722087.

Exact counts workflows with all sixteen field decisions correct. Coverage counts workflows with all four complete or missing decisions correct. False complete and false missing each have 24 opportunities. Fields counts correct inclusion decisions. Named counts correct event labels. The calibrated cutoff uses development data only.

| Weights | Prompt or cutoff | Exact /12 | Coverage /12 | False complete | False missing | Fields /192 | Named /192 | Cutoff |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| base | direct | 0 | 2 | 3 | 14 | 137 | — | — |
| base | calibrated | 0 | 2 | 3 | 14 | 135 | — | -0.25 |
| base | event | 0 | 1 | 6 | 13 | 122 | 72 | — |
| direct-41 | direct | 0 | 3 | 0 | 24 | 96 | — | — |
| direct-41 | calibrated | 0 | 4 | 20 | 0 | 95 | — | -0.875 |
| direct-41 | event | 0 | 3 | 0 | 24 | 101 | 33 | — |
| event-41 | direct | 0 | 2 | 9 | 12 | 130 | — | — |
| event-41 | calibrated | 1 | 3 | 10 | 5 | 132 | — | -0.125 |
| event-41 | event | 0 | 2 | 13 | 6 | 107 | 76 | — |
| direct-42 | direct | 0 | 4 | 20 | 0 | 99 | — | — |
| direct-42 | calibrated | 0 | 4 | 20 | 0 | 99 | — | 0 |
| direct-42 | event | 0 | 1 | 10 | 12 | 101 | 73 | — |
| event-42 | direct | 0 | 2 | 12 | 7 | 123 | — | — |
| event-42 | calibrated | 0 | 3 | 2 | 16 | 112 | — | 0.875 |
| event-42 | event | 0 | 4 | 16 | 3 | 130 | 106 | — |
| direct-43 | direct | 0 | 3 | 19 | 2 | 103 | — | — |
| direct-43 | calibrated | 0 | 1 | 10 | 12 | 114 | — | 0.125 |
| direct-43 | event | 0 | 1 | 10 | 11 | 101 | 71 | — |
| event-43 | direct | 0 | 1 | 9 | 12 | 126 | — | — |
| event-43 | calibrated | 0 | 1 | 9 | 12 | 126 | — | 0 |
| event-43 | event | 0 | 2 | 17 | 7 | 116 | 83 | — |

## Halo training budgets

| Run | Attended tokens | Supervised tokens |
|---|---:|---:|
| direct-41 | 17502 | 1008 |
| event-41 | 18366 | 1008 |
| direct-42 | 17502 | 1008 |
| event-42 | 18366 | 1008 |
| direct-43 | 17502 | 1008 |
| event-43 | 18366 | 1008 |
