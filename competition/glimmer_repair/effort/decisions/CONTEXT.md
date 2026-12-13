# How often does the choice of metric matter?

The [interactive example](same-totals.html) deliberately makes the preferred setting reverse. We checked how often a similar reversal appears in recorded agent evaluations. This is a separate descriptive analysis. We kept these runs out of training. A later [ranking audit](../audit/cell/FIELD.md) executed frozen Glimmer queries locally on aggregates of these records.

We used [METR’s public Time Horizon 1.1 run records](https://github.com/METR/eval-analysis-public/tree/52cb829c7a2efb2d659285c4b1768d191d97f8d2/reports/time-horizon-1-1/data/raw). For each agent alias and versioned task, choose two observed executions uniformly without replacement. What fraction of possible pairs have at least one success? What fraction have two? The gap is exactly the fraction with mixed outcomes.

Across 20 eligible aliases, the median gap was **7.30 percentage points**. Each alias uses its own eligible tasks for this statistic. It measures disagreement between definitions on recorded runs. It cannot predict what a new deployment will achieve.

For rankings, compare two aliases only on shared tasks with at least two runs each. Match task source, ID and version. Exclude humans and missing versions. Weight each shared task equally. Count a reversal only if the higher-scoring alias changes strictly. The one-point sensitivity check requires both winning margins to reach one percentage point.

| Descriptive slice | Comparisons | Tied on either metric | Reversals | Reversals clearing one point |
|---|---:|---:|---:|---:|
| At least 30 shared tasks | 190 | 0 | 4 | 1 |
| Also match recorded scaffold | 153 | 18 | 8 | 0 |
| SWAA source only | 153 | 46 | 12 | 0 |
| At least 100 shared tasks | 154 | 0 | 2 | 0 |

The slices overlap. The same agents and tasks recur. Small differences may be sampling noise. The logs cover several task sources and agent configurations. This is our reanalysis, with different weighting and a different question from METR’s time horizon. We found little evidence of large rank reversals. A more defensible motivation is that a dashboard can materially misstate reliability even when the ordering stays the same.

## Reproduce separately

The [aggregate results](context.json) contain no raw runs. The script checks the snapshot hash. Keep downloaded data outside the repository.

```bash
curl -fsSL https://raw.githubusercontent.com/METR/eval-analysis-public/52cb829c7a2efb2d659285c4b1768d191d97f8d2/reports/time-horizon-1-1/data/raw/runs.jsonl -o /tmp/metr-runs.jsonl
python -m competition.glimmer_repair.effort.decisions.context /tmp/metr-runs.jsonl
```

## Related work

[Gardner et al.](https://aclanthology.org/2020.findings-emnlp.117/) studied small meaning-changing edits. [Zhong et al.](https://aclanthology.org/2020.emnlp-main.29/) evaluated SQL on multiple databases. [Dr.Spider](https://arxiv.org/abs/2301.08881) tested text-to-SQL robustness under perturbations. [τ-bench](https://arxiv.org/abs/2406.12045) measured agent reliability over repeated trials.

Our narrower question is whether putting related metric definitions together in Halo training helps an analyst preserve their distinction when the logging policy changes. The shuffled control and paired logs with identical marginal totals test that question. We make no priority claim for contrast sets, execution-based grading or repeated-run metrics.
