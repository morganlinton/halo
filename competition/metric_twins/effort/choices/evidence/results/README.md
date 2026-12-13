# When can Glimmer recommend a rollout?

The [protocol](../README.md) and inputs were frozen at 93cd1778. The vocabulary check was fixed at aac28385 and the record challenge at 66ca4182. We added the latter after seeing ordinary seed 41. We used all nine adapters without selecting one. The old reserved quiz remains untouched.

## Original decisions

Each case has two sides and two wordings per side. A case earns one point only when all four actions match. An unsupported estimate means choosing to estimate when assignment or outcomes do not support it. An unnecessary request means asking for evidence when a description or estimate was possible.

| Model | Cases /12 | Actions /48 | Unsupported estimates /24 | Unnecessary requests /24 |
|---|---:|---:|---:|---:|
| base | 2 | 28 | 8 | 0 |
| ordinary-41 | 12 | 48 | 0 | 0 |
| shuffled-41 | 8 | 42 | 2 | 2 |
| paired-41 | 10 | 45 | 0 | 3 |
| ordinary-42 | 8 | 43 | 0 | 5 |
| shuffled-42 | 9 | 42 | 0 | 6 |
| paired-42 | 9 | 43 | 0 | 5 |
| ordinary-43 | 9 | 43 | 0 | 4 |
| shuffled-43 | 7 | 40 | 0 | 8 |
| paired-43 | 9 | 42 | 0 | 6 |

Matched minus shuffled by seed was 2, 0, 2. The mean difference was 1.333 of twelve. The same twelve cases recur across seeds. They do not become independent observations.

## Stress tests

Rotated letters and action words reuse exactly the same evidence. The all-formats column requires every answer under all three formats. Record checks are separate and require both sides of a new pair under the original labels.

| Model | Rotated /12 | Words /12 | All formats /12 | Record checks /16 | Record actions /32 |
|---|---:|---:|---:|---:|---:|
| base | 4 | 1 | 1 | 0 | 11 |
| ordinary-41 | 12 | 11 | 11 | 5 | 20 |
| shuffled-41 | 9 | 9 | 8 | 6 | 20 |
| paired-41 | 10 | 9 | 9 | 3 | 17 |
| ordinary-42 | 8 | 9 | 8 | 5 | 19 |
| shuffled-42 | 9 | 9 | 9 | 5 | 21 |
| paired-42 | 9 | 7 | 7 | 5 | 21 |
| ordinary-43 | 9 | 9 | 8 | 4 | 20 |
| shuffled-43 | 8 | 7 | 7 | 4 | 19 |
| paired-43 | 9 | 9 | 8 | 4 | 20 |

[Original predictions and scores](original/scores.json) include the full confusion counts. [Transfer scores](transfer/scores.json) list errors, invalid outputs and unchanged letters. The saved predictions sit beside the scores. We trained one epoch per seed. Matched and shuffled each used 34,547 rendered tokens. Separate turns used 37,355 because they repeat the system prefix. Each arm saw exactly 36 examples per action.

These are synthetic, project-authored cases with a narrow action menu. They test whether a model selects the right analysis under explicit assumptions. They cannot establish the best real coding agent, the magnitude of a policy effect or broad causal reasoning.

## What the comparison supports

Ordinary training averaged 9.67 original cases and matched training averaged 9.33. Matched conversations beat shuffled conversations in two seeds and tied in one. Ordinary and matched training both avoided unsupported estimates in all three runs on the original cases. They sometimes withheld an answer unnecessarily. Changing the answer vocabulary preserved many gains. On the harder record pairs ordinary scored 5, 5 and 4. Matched scored 3, 5 and 4. These results support a benefit from supervised training in this setting. They leave the value of matching questions over ordinary training unresolved.

The ledger example exposes a specific error. Of 80 assignments, 75 have known outcomes. Five backup failures either fill all five gaps or duplicate known IDs. The first version permits an estimate of 51/80. The second leaves five unknowns. All nine adapters requested outcomes in both versions. A future experiment could teach models to check whether records cover the entire assigned population before requesting evidence. Test on new sources with partial overlaps and ambiguous identifiers. Include an ordinary baseline with the same examples and a deterministic set-coverage calculator.
