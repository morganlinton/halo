# Ask for one concrete example

If analysts disagree about what a retry costs, ask what the dashboard should count on one tiny case. The user sees an opening attempt and two possible backups. Each is a pass flag and a token bill. They supply the contribution of that one case before any averaging. For a probability, enter zero or one.

Try the fictional example below. The opener failed and cost one token. The same agent's backup failed and cost two. The other agent's backup failed and cost one. The question asks for the same agent's backup bill alone. Enter two. The command prints the remaining candidate for inspection. Enter nine to see what happens when none fits. Keep the same input file between commands.

```bash
m=competition.glimmer_repair.effort.audit.policy_sql.clarify.ask
p=competition/glimmer_repair/effort/audit/policy_sql/clarify/example.json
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
  python -m competition.glimmer_repair.effort.audit.policy_sql.clarify.score "$study" > "/tmp/$study-check.json"
done
```

## Results

On the 32 interface swap requests, voting solved 14 and made 18 mistakes. One targeted reply solved 20, made ten mistakes and declined two. On the 48 Variety requests, voting solved 21 and made 27 mistakes. One targeted reply solved 29, made eleven mistakes and declined eight. In both studies it also beat the average random check under the rule above. Complete pairs rose from zero to one and from one to three.

The simulated reply is always exact. Choosing an example can help when at least one model already wrote a good query. It cannot recover a missing answer. Seven model predictions and an informed reply cost more than a single prediction. Some queries agree on the example and fail on other histories. Some formulas disagree on one ordered example yet have the same correct average. The four-row comparison explains why.

| Quiz | Method | Correct | Wrong | Declined | Pairs |
|---|---|---:|---:|---:|---:|
| crossover | vote | 14 | 18 | 0 | 0 |
| crossover | random_mean | 17.34375 | 12.828125 | 1.828125 | 0.15625 |
| crossover | active | 20 | 10 | 2 | 1 |
| crossover | available | 23 | 0 | 9 | 1 |
| variety | vote | 21 | 27 | 0 | 1 |
| variety | random_mean | 24.03125 | 19.875 | 4.09375 | 1.65625 |
| variety | active | 29 | 11 | 8 | 3 |
| variety | available | 33 | 0 | 15 | 4 |

Available is a ceiling with perfect hindsight. Its declines mean no eligible prediction passed. The [four-row comparison](../equivalence/README.md) explains when different contributions have identical expectations. The [matched follow-up](transfer/README.md) gives each individual model the same number of attempts.

## Inspect a real choice

Build the offline example below and enter 95. The opening failure costs two. The other agent fixes the issue for three. One successful run adds ninety. The selected query changes from one correct history out of twenty to all twenty. This is a deliberately selected success. The menu includes all eighty questions, including declines and errors.

```bash
python -m competition.glimmer_repair.effort.audit.policy_sql.clarify.demo /tmp/one-number.html
```
