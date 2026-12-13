# Which fields count?

The matched method did not pass the [advance rule](../README.md) fixed at 9411bbc5.

Each pair has two goals and two presentations. Exact requires every field choice to be right throughout. Decision only checks whether all assigned IDs have a verdict. False complete counts individual incomplete reports called complete. False missing counts the reverse. Each error column has 64 opportunities per run.

| Run | Exact /32 | Decision /32 | False complete | False missing | Training tokens |
|---|---:|---:|---:|---:|---:|
| overlap | 0 | 8 | 4 | 60 | — |
| base | 0 | 12 | 7 | 30 | — |
| ordinary-41 | 0 | 8 | 64 | 0 | 14236.0 |
| matched-41 | 0 | 11 | 9 | 24 | 8980.0 |
| shuffled-41 | 0 | 9 | 26 | 12 | 8980.0 |
| ordinary-42 | 0 | 8 | 0 | 64 | 14236.0 |
| matched-42 | 0 | 8 | 64 | 0 | 8980.0 |
| shuffled-42 | 0 | 6 | 31 | 13 | 8980.0 |
| ordinary-43 | 0 | 12 | 21 | 9 | 14236.0 |
| matched-43 | 0 | 9 | 7 | 37 | 8980.0 |
| shuffled-43 | 0 | 13 | 12 | 20 | 8980.0 |

## Same pairs solved in every training run

| Method | Exact /32 | Decision /32 |
|---|---:|---:|
| ordinary | 0 | 0 |
| matched | 0 | 0 |
| shuffled | 0 | 2 |

## Exact pairs by workflow

Each workflow contributes four related pairs. Triples follow seed order 41, 42, 43. Original Glimmer ran once.

| Workflow | Original | Ordinary | Matched | Shuffled |
|---|---:|---:|---:|---:|
| migration | 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |
| agent patch | 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |
| job | 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |
| suggestion | 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |
| change | 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |
| repair | 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |
| agent run | 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |
| documentation | 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |

## Individual choices

After the first seed scored zero exact pairs, we added this diagnostic. Each field appears under two goals. Switch and Stay count fields judged correctly under both goals, split by whether eligibility should change. Each presentation counts separately. Extra means accepting an irrelevant field. Missed means rejecting a relevant field.

| Run | Correct /512 | Extra /288 | Missed /224 | Switch /160 | Stay /96 |
|---|---:|---:|---:|---:|---:|
| base | 387 | 42 | 83 | 71 | 72 |
| ordinary-41 | 227 | 285 | 0 | 1 | 32 |
| matched-41 | 391 | 48 | 73 | 69 | 80 |
| shuffled-41 | 375 | 115 | 22 | 51 | 80 |
| ordinary-42 | 288 | 0 | 224 | 0 | 64 |
| matched-42 | 226 | 286 | 0 | 2 | 32 |
| shuffled-42 | 338 | 126 | 48 | 49 | 61 |
| ordinary-43 | 365 | 99 | 48 | 49 | 74 |
| matched-43 | 356 | 27 | 129 | 58 | 66 |
| shuffled-43 | 389 | 64 | 59 | 62 | 86 |

## Does the score move in the right direction?

We added this diagnostic after seeing opposing response biases in the first two seeds. For each field that changes eligibility, compare its Y minus N score under the two goals. Count a win when the eligible goal gets the higher score. A model can rank the goals correctly while answering yes to both. We keep the original decision threshold throughout.

| Run | Higher when eligible /160 | Ties /160 |
|---|---:|---:|
| base | 142 | 7 |
| ordinary-41 | 41 | 111 |
| matched-41 | 147 | 5 |
| shuffled-41 | 140 | 8 |
| ordinary-42 | 85 | 57 |
| matched-42 | 105 | 43 |
| shuffled-42 | 101 | 49 |
| ordinary-43 | 65 | 87 |
| matched-43 | 122 | 18 |
| shuffled-43 | 121 | 20 |
