# When do two retry formulas really disagree?

Two analysts can give different answers about one ordered pair of attempts and still compute exactly the same dashboard metric. Suppose we draw two distinct runs by the same agent uniformly. The chance of a loss followed by a win equals the chance of a win followed by a loss. Every ordered pair has a reverse. Asking which individual order counts can reject an equally good estimator of that average.

This checker takes two [short SQL rules](../README.md) and a finite list of possible token bills. Under the sampling assumptions below, it either establishes equality of their exact averages on **every history over those bills**, or constructs one issue with two runs per agent on which the averages differ. It executes both expanded SQLite queries on the disagreement before reporting it. Neither the question nor an answer key enters the comparison.

## Try it

Use Python 3.12 on macOS or Linux with libseccomp. The first command exits zero. The second exits one and writes a four-row database. Use a fresh path. The table is named logs. Validation or execution errors raise an exception and provide no conclusion.

```bash
m=competition.glimmer_repair.effort.audit.policy_sql.equivalence.compare
python -m "$m" 'SELECT (1-ok1)*ok2 FROM repeat_draws' 'SELECT ok1*(1-ok2) FROM repeat_draws' --prices 1 2
python -m "$m" 'SELECT (1-ok1)*ok2 FROM switch_draws' 'SELECT ok1*(1-ok2) FROM switch_draws' --prices 1 2 --save /tmp/disagreement.sqlite
```

The second comparison hands work to the other agent. Give the first agent two failures and the other two wins. A handoff rescues every issue started by the first agent. It spoils none. Four rows are the smallest allowed history here because each agent needs two distinct attempts. Repeated outcomes remain separate rows.

## Why four rows suffice

An attempt type records its binary outcome and token bill. Identical types can appear in distinct rows. Both rules operate on one ordered draw at a time. Tickets are equally weighted. Each has two agents and at least two recorded runs per agent. Within an agent draw uniformly without replacement. Across agents draw independently. It is enough to check a single ticket because averaging equal values preserves equality.

- **Both switch.** Compare contributions for every pair of types x and y. Any difference survives on a ticket with two copies of x for A and two copies of y for B. If all contributions agree, so do all averages.
- **Both repeat.** Compare the sum over the two orders for each x and y, including x equal to y. A difference survives on a ticket with x and y for A. Otherwise every unordered pair of distinct rows contributes the same sum to both averages.
- **One of each.** Call the repeat contribution R and the switch contribution S. First require R(x,x) = S(x,y) for every x and y. Duplicate each agent's type to expose any failure. This makes the switch contribution independent of the backup. Next require R(x,y) + R(y,x) = R(x,x) + R(y,y). Put x and y together for A to expose any failure. If both identities hold, each starter row contributes its diagonal value once per possible partner. Dividing by the number of ordered pairs gives the mean diagonal value, exactly the switch expectation.

## Limits

The implementation evaluates scalar expressions with the isolated SQLite worker. It accepts only complete grids of finite integer contributions with magnitude at most 2 to the power 52. It compares the resulting values with exact integer arithmetic. SQLite can round intermediate arithmetic and final averages. Equality refers to exact averages of the evaluated contributions. A strict difference can be smaller than a benchmark tolerance. The result does not cover unlisted prices, arbitrary SQL, different sampling weights, feedback, missing data or whether either rule answers the user's question. Try a bill just above a threshold before trusting a comparison. For example, checking only 1 and 100 cannot distinguish “above 100” from zero.

## Audit the archived passes

This additional stress test preserves every original score. It takes only short queries that passed all original synthetic histories, including individual prompt variants. It compares them with their reference using both outcomes at every price from 1 through 256, plus half, equal and double selected thresholds and their immediate neighbors. See CENTERS in audit.py for the exact list. That gives 388 prices, 776 types and 602,176 ordered type combinations per distinct expression. Repeated answers share cached matrices. Unsupported cases stay visible. A pass here is bounded evidence. It cannot certify arbitrary new policies.

The following optional CPU replay can take hours. Use an empty cache directory under your control and reuse it across studies. It stores numerical grids outside Git. Each report includes the complete price list, references, predictions, results and any disagreement rows.

```bash
m=competition.glimmer_repair.effort.audit.policy_sql.equivalence.audit
for s in policy crossover variety transfer; do
  python -m "$m" "$s" /tmp/metric-grid-cache > "/tmp/$s-grid.json"
done
```

## Results

The checker found no disagreement on the stated domain. It certified 1,136 of 1,137 passing predictions. These are repeated answers. Counting a reference and prediction only once within each study gives 387 certificates in 388 comparisons. This check says nothing about the many queries that failed the initial tests.

Four certified answers use different individual contributions. Three reverse the win and loss when drawing twice from the same agent. The fourth charges a different run when both attempts fail. Reversing the ordered draws cancels the difference. The one unsupported expression averages the two binary outcomes with division by 2.0. Its contributions can be halves. By inspection its expected value also equals the first outcome's expectation because both draws have the same marginal distribution. We keep it outside the automated count.

| Study | Passing predictions | Distinct comparisons within study | Certified comparisons | Unsupported |
| --- | ---: | ---: | ---: | ---: |
| Policy | 244 | 62 | 62 | 0 |
| Interface swap | 71 | 44 | 44 | 0 |
| Variety | 85 | 63 | 63 | 0 |
| Equal attempts | 737 | 219 | 218 | 1 |

All four [reports](results/) matched byte for byte on macOS and in the pinned Linux Halo image. See [verification](verification.json) for versions and hashes.
