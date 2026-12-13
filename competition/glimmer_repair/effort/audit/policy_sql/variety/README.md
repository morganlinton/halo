# Can more varied formulas help Glimmer combine unfamiliar rules?

We designed this study after seeing zero complete wins on the new combinations in the parent study. We froze these new questions and the comparison before launching. Do not use them to tune the models. They are project-written tests of transfer within one sampling contract.

The original short-SQL adapters saw 16 policy expressions on six layouts under two backup choices. Variety sees 96 distinct expressions, each under both choices on one layout. The 96 include recurring structures with different conditions or amounts. We keep the other 192 lessons, shuffle, inference prompt, helper, examples per update and training seeds fixed. The expressions, question wording, answer lengths and distribution across layouts change together. We report actual tokens. This comparison tests the whole change.

The quiz uses a new layout and six distinctions involving review fees, caps, half-price rescues, combined budgets, unequal payouts and disagreement. Each appears with either backup, yielding twelve possible points. A point needs both meanings in both phrasings on all twenty histories. Report individual questions, unusable executions, original development and ARC checks. Count a directional improvement only if Variety beats the original short-SQL adapter at least twice in three matched seeds and on average, and beats prompted base by the same rule. Also report the earlier selected adapter. Keep the original submission choice fixed.

The CPU check compares 96 practice expressions with separate arithmetic on 1,600 inputs each. It checks all reference queries against explicit draws and requires agreement and separation for every pair. Even choosing from all 112 old and new practice expressions with either backup cannot solve a single whole question by copying unchanged. Fragments and operations recur. The questions cover only one new layout.

Use the parent study's archive recipe, pinned ARC input and volume with the original selected and projection weights. These three commands incur H200 charges. Replay the archived predictions with the final command on CPU.

```bash
for seed in 41 42 43; do
  modal run --detach competition/glimmer_repair/effort/audit/policy_sql/variety/modal_run.py::compare --seed "$seed"
done
python -m competition.glimmer_repair.effort.audit.policy_sql.variety.score competition/glimmer_repair/effort/audit/policy_sql/variety/results > /tmp/variety.json
```

## Results

Variety solved 26, 16 and 14 of 48 individual requests across all twenty histories. The previous short-SQL adapters solved 5, 12 and 7. Original Glimmer solved three. Only eight individual successes survived all three Variety runs.

On complete pairs, Variety scored 1, 0 and 1 out of twelve. Every control scored zero. This clears the directional rule by the smallest possible margin. Both wins came from the same distinction. The backup switches agents and the budget applies either to each invoice or to their sum. Training still fails on most combinations.

Variety used 129,738 tokens against 126,472, about 2.6% more. Its earlier development scores ranged from six to fifteen of sixteen. Every model passed the 32 science questions. That small check cannot rule out other regressions.

| Model | Complete /12 | Single /48 | Correct /960 | Unusable /960 | Dev /16 | ARC /32 |
|---|---:|---:|---:|---:|---:|---:|
| base | 0 | 3 | 122 | 340 | 4 | 32 |
| selected | 0 | 2 | 91 | 420 | 14 | 32 |
| projection-41 | 0 | 5 | 157 | 0 | 7 | 32 |
| variety-41 | 1 | 26 | 565 | 20 | 15 | 32 |
| projection-42 | 0 | 12 | 306 | 0 | 7 | 32 |
| variety-42 | 0 | 16 | 369 | 0 | 12 | 32 |
| projection-43 | 0 | 7 | 218 | 20 | 7 | 32 |
| variety-43 | 1 | 14 | 345 | 0 | 6 | 32 |

Correct and Unusable count executions on twenty histories for each of 48 requests. Dev reuses the original development quiz. One AppCreate request hit a rate limit before any worker started. The retry ran the frozen code.
