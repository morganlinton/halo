# Can Glimmer account for every assigned item?

With four worked examples, original Glimmer selected sources for the calculator and solved 6 of 36 record pairs. Ordinary Halo training raised that to 27, 26 and 30. All three runs solved the same 22 pairs. Even giving the original full credit for every invalid output while holding its valid answers fixed would yield at most 23. See the [consistency check](consistency.md).

Changing the goal exposed a weakness. With examples, ordinary training solved 7, 6 and 9 of 16 pairs against 5 for original Glimmer. Shuffled conversations solved 11, 12 and 11, but picked exactly the right sources on only 5, 8 and 5. They also declared incomplete reports complete 16 times across the three runs. Matching twins gave no consistent advantage over shuffling. We keep the original SQL candidate and treat this as exploratory evidence.

Try incident 702 in the [offline viewer](../README.md#replay-and-illustration). All three ordinary selectors with examples picked B and C in the first presentation. B records resolution time. Only C records first response, and it omits 702. Combining them hides the gap. A next experiment could hold the records fixed during practice and vary which event counts. Test on fresh workflows, require exact sources and count false claims of completeness separately. Include a constrained output control so every model returns valid source sets.

## How to read the scores

The [study plan](../README.md) fixes the first comparison at 58e3b16c. We added the question change test at 8ae2488e before inspecting predictions. The worked examples at aed8dfb1 follow a formatting failure in the original baseline. We used every saved adapter.

Each pair has two sides and two presentations. A point requires all four decisions. The source column requires the exact eligible set on all four. A model can choose an incorrect source and still reach the right decision. Invalid responses count as failures. False complete and false missing count individual decisions. The exact gaps column tests the IDs reported or calculated. A dash means the interface does not supply that information.

Direct and witness answer without tools. Witness names missing IDs first. Sources, paired and shuffled select fields for the same deterministic calculator. Sources trains on separate questions. Paired groups related questions and shuffled rotates the second question across projects. All comparisons use seeds 41, 42 and 43.

## Change the records

Each score in the first three columns is out of 36 pairs. The last three columns count errors across 144 prompts. See the [case lists and breakdowns](primary/scores.json).

| Run | Decisions | Exact gaps | Exact sources | False complete | False missing | Invalid |
|---|---:|---:|---:|---:|---:|---:|
| base-direct | 6 | — | — | 0 | 72 | 0 |
| base-witness | 0 | 0 | — | 0 | 0 | 144 |
| base-sources | 0 | 0 | 0 | 0 | 18 | 103 |
| direct-41 | 5 | — | — | 64 | 7 | 0 |
| witness-41 | 6 | 6 | — | 72 | 0 | 0 |
| sources-41 | 23 | 21 | 17 | 3 | 18 | 0 |
| paired-41 | 10 | 5 | 4 | 2 | 40 | 7 |
| shuffled-41 | 26 | 25 | 22 | 4 | 12 | 0 |
| direct-42 | 6 | — | — | 72 | 0 | 0 |
| witness-42 | 6 | 6 | — | 72 | 0 | 0 |
| sources-42 | 22 | 20 | 15 | 2 | 23 | 0 |
| paired-42 | 15 | 8 | 8 | 1 | 39 | 0 |
| shuffled-42 | 20 | 17 | 14 | 1 | 30 | 0 |
| direct-43 | 6 | — | — | 0 | 72 | 0 |
| witness-43 | 5 | 5 | — | 70 | 1 | 0 |
| sources-43 | 29 | 26 | 23 | 2 | 6 | 0 |
| paired-43 | 24 | 21 | 20 | 1 | 16 | 0 |
| shuffled-43 | 27 | 27 | 17 | 7 | 8 | 0 |

## Change the question

Each score in the first three columns is out of 16 pairs. The last three columns count errors across 64 prompts. See the [case lists and breakdowns](switch/scores.json).

| Run | Decisions | Exact gaps | Exact sources | False complete | False missing | Invalid |
|---|---:|---:|---:|---:|---:|---:|
| base-direct | 2 | — | — | 0 | 32 | 0 |
| base-witness | 0 | 0 | — | 0 | 1 | 58 |
| base-sources | 1 | 0 | 0 | 1 | 7 | 32 |
| direct-41 | 1 | — | — | 26 | 7 | 0 |
| witness-41 | 2 | 2 | — | 30 | 0 | 1 |
| sources-41 | 7 | 4 | 2 | 12 | 5 | 0 |
| paired-41 | 6 | 5 | 4 | 7 | 12 | 0 |
| shuffled-41 | 6 | 5 | 2 | 15 | 2 | 0 |
| direct-42 | 2 | — | — | 32 | 0 | 0 |
| witness-42 | 2 | 2 | — | 32 | 0 | 0 |
| sources-42 | 7 | 6 | 3 | 11 | 4 | 0 |
| paired-42 | 5 | 3 | 1 | 14 | 4 | 0 |
| shuffled-42 | 10 | 9 | 4 | 9 | 1 | 0 |
| direct-43 | 2 | — | — | 0 | 32 | 0 |
| witness-43 | 4 | 2 | — | 22 | 1 | 1 |
| sources-43 | 7 | 6 | 4 | 14 | 2 | 0 |
| paired-43 | 7 | 4 | 4 | 7 | 5 | 0 |
| shuffled-43 | 6 | 5 | 2 | 18 | 0 | 0 |

## Change the records with worked examples

Each score in the first three columns is out of 36 pairs. The last three columns count errors across 144 prompts. See the [case lists and breakdowns](examples/scores.json).

| Run | Decisions | Exact gaps | Exact sources | False complete | False missing | Invalid |
|---|---:|---:|---:|---:|---:|---:|
| base-direct | 6 | — | — | 1 | 66 | 0 |
| base-witness | 6 | 0 | — | 0 | 69 | 0 |
| base-sources | 6 | 5 | 4 | 0 | 23 | 33 |
| direct-41 | 7 | — | — | 18 | 39 | 0 |
| witness-41 | 8 | 6 | — | 48 | 1 | 0 |
| sources-41 | 27 | 24 | 23 | 0 | 13 | 0 |
| paired-41 | 23 | 20 | 20 | 0 | 26 | 0 |
| shuffled-41 | 32 | 32 | 31 | 0 | 6 | 0 |
| direct-42 | 6 | — | — | 63 | 3 | 0 |
| witness-42 | 6 | 4 | — | 48 | 4 | 0 |
| sources-42 | 26 | 23 | 21 | 0 | 15 | 0 |
| paired-42 | 20 | 17 | 16 | 0 | 23 | 0 |
| shuffled-42 | 25 | 22 | 21 | 1 | 18 | 0 |
| direct-43 | 5 | — | — | 2 | 67 | 0 |
| witness-43 | 10 | 6 | — | 32 | 8 | 0 |
| sources-43 | 30 | 29 | 29 | 1 | 6 | 0 |
| paired-43 | 31 | 30 | 30 | 0 | 7 | 0 |
| shuffled-43 | 32 | 31 | 29 | 1 | 4 | 0 |

## Change the question with worked examples

Each score in the first three columns is out of 16 pairs. The last three columns count errors across 64 prompts. See the [case lists and breakdowns](switch-examples/scores.json).

| Run | Decisions | Exact gaps | Exact sources | False complete | False missing | Invalid |
|---|---:|---:|---:|---:|---:|---:|
| base-direct | 5 | — | — | 1 | 21 | 0 |
| base-witness | 4 | 3 | — | 2 | 21 | 0 |
| base-sources | 5 | 4 | 3 | 3 | 16 | 0 |
| direct-41 | 3 | — | — | 3 | 25 | 0 |
| witness-41 | 6 | 4 | — | 19 | 0 | 0 |
| sources-41 | 7 | 6 | 5 | 3 | 14 | 0 |
| paired-41 | 8 | 6 | 5 | 6 | 7 | 0 |
| shuffled-41 | 11 | 9 | 5 | 4 | 4 | 0 |
| direct-42 | 2 | — | — | 20 | 9 | 0 |
| witness-42 | 5 | 4 | — | 18 | 0 | 1 |
| sources-42 | 6 | 5 | 4 | 4 | 9 | 0 |
| paired-42 | 8 | 6 | 5 | 3 | 7 | 0 |
| shuffled-42 | 12 | 10 | 8 | 5 | 1 | 0 |
| direct-43 | 3 | — | — | 0 | 25 | 0 |
| witness-43 | 7 | 5 | — | 17 | 0 | 0 |
| sources-43 | 9 | 6 | 5 | 2 | 7 | 0 |
| paired-43 | 11 | 8 | 7 | 2 | 4 | 0 |
| shuffled-43 | 11 | 9 | 5 | 7 | 0 | 0 |

## Simple checks

An exploratory nearest-description baseline compares character sequences of length three to five with the training fields using TF-IDF cosine similarity. It inherits eligibility from the closest match and uses the same calculator. It solved 11 of 36 record pairs and 2 of 16 question pairs. Accepting every source solved 6 and 3 respectively. See [reference scores](reference.json). Both checks were added after seeing early predictions.

The records and their boundaries are supplied. Each study shares terminology and templates, and the two presentations reuse evidence. These are designed challenges. They do not estimate field performance or establish a deployment benefit.

## The 80 builds

With explicit IDs, the original selector and all three ordinary selectors solved both versions in both orders. The original dropped a relevant source in one presentation and still got the decision right. Every direct model missed the pair. This illustrates why we inspect sources. It changes the earlier task and supplies the record boundaries. It is outside both scores. See [plain](ledger/scores.json) and [worked](ledger-examples/scores.json) predictions and scores.

The [training job](training-job.json) scored the primary prompts. The [replay job](comparison-job.json) loaded the same weights for the remaining prompts. The study plan includes commands to reproduce both and verify the archive.
