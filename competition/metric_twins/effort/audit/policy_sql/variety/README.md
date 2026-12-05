# Can more varied formulas help Glimmer combine unfamiliar rules?

We designed this study after seeing zero complete wins on the new combinations in the parent study. We froze these new questions and the comparison before launching. Do not use them to tune the models. They are project-written tests of transfer within one sampling contract.

The original short-SQL adapters saw 16 policy expressions on six layouts under two backup choices. Variety sees 96 distinct expressions, each under both choices on one layout. The 96 include recurring structures with different conditions or amounts. We keep the other 192 lessons, shuffle, inference prompt, helper, examples per update and training seeds fixed. The expressions, question wording, answer lengths and distribution across layouts change together. We report actual tokens. This comparison tests the whole change.

The quiz uses a new layout and six distinctions involving review fees, caps, half-price rescues, combined budgets, unequal payouts and disagreement. Each appears with either backup, yielding twelve possible points. A point needs both meanings in both phrasings on all twenty histories. Report individual questions, unusable executions, original development and ARC checks. Count a directional improvement only if Variety beats the original short-SQL adapter at least twice in three matched seeds and on average, and beats prompted base by the same rule. Also report the earlier selected adapter. Keep the original submission choice fixed.

The CPU check compares 96 practice expressions with separate arithmetic on 1,600 inputs each. It checks all reference queries against explicit draws and requires agreement and separation for every pair. Even choosing from all 112 old and new practice expressions with either backup cannot solve a single whole question by copying unchanged. Fragments and operations recur. The questions cover only one new layout.

Use the parent study's archive recipe, pinned ARC input and volume with the original selected and projection weights. These three commands incur H200 charges. Replay the archived predictions with the final command on CPU.

```bash
for seed in 41 42 43; do
  modal run --detach competition/metric_twins/effort/audit/policy_sql/variety/modal_run.py::compare --seed "$seed"
done
python -m competition.metric_twins.effort.audit.policy_sql.variety.score competition/metric_twins/effort/audit/policy_sql/variety/results > /tmp/variety.json
```
