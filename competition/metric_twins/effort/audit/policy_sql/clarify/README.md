# Ask for one concrete example

If analysts disagree about what a retry costs, ask what the dashboard should count on one tiny case. The user sees an opening attempt and two possible backups. Each is a pass flag and a token bill. They supply the contribution of that one case before any averaging. For a probability, enter zero or one.

Try the fictional example below. The opener failed and cost one token. The same agent's backup failed and cost two. The other agent's backup failed and cost one. The question asks for the same agent's backup bill alone. Enter two. The command prints the remaining candidate for inspection. Enter nine to see what happens when none fits. Keep the same input file between commands.

```bash
m=competition.metric_twins.effort.audit.policy_sql.clarify.ask
p=competition/metric_twins/effort/audit/policy_sql/clarify/example.json
python -m "$m" "$p"
python -m "$m" "$p" --value 2
```

A caller supplies the question, including the routing instruction, and candidate short SQL strings as JSON. The tool runs expressions only in the isolated evaluator on synthetic cases. Inspect the surviving rule before using it. Agreement on one case cannot establish correctness. This tool assumes two agents, interchangeable attempts and the averaging contract in the [parent study](../README.md).

## Frozen diagnostic

We saw the interface swap results before designing this analysis. We fixed the procedure before inspecting the new variety scores. Both studies use project-authored questions. No real person supplied answers. The simulated user always knows the exact contribution. A wrong reply can remove every correct candidate.

Use all seven models from the swap with the short interface. For Variety use base and both sets of three matched short-SQL adapters. Exclude the earlier selected adapter from this panel. Reject expressions that fail validation or fail to return one finite number on each of 256 examples. Examples combine all outcomes with bills built from question constants and fixed random draws. Each usable model gets one vote. Group by the vector of outputs rounded to eight decimals. Choose the largest group, then the shortest original answer, then its digest and model label to break ties.

Compare that vote with a single reply on the case that minimizes the sum of squared group sizes by predicted value. The first case breaks ties. Filter by the reply, vote again and decline if no candidate remains. Also use one uniform random case per question over 64 seeded repetitions. Report all draws and their mean. Available is an unattainable selector that knows which eligible candidates pass the entire quiz. It bounds selection from this panel. Individual after check filters each analyst using the panel's example.

Keep every question in the denominator. Count correct, wrong, declined and complete pairs separately. A pair needs four correct answers on every original history. Declines earn zero. Call the targeted check useful on a study only if it reduces wrong answers versus voting, keeps at least as many correct answers, and beats a random check on correct answers without increasing wrong answers. These are descriptive comparisons. This test supplies extra human information and seven predictions per question. Report it separately from training gains.

```bash
for study in crossover variety; do
  python -m competition.metric_twins.effort.audit.policy_sql.clarify.score "$study" > "/tmp/$study-check.json"
done
```
