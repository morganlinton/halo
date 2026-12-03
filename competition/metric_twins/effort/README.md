# Metric Twins for coding agents

**When is extra reasoning worth paying for?** Give the same coding issues to each model and effort setting. Change one constraint, such as whether retries count, and check whether the recommendation changes for the right reason.

## Try the prototype

```bash
python -m competition.metric_twins.effort.demo /tmp/effort.html
python -m unittest competition.metric_twins.effort.test_trials
```

Open the HTML file locally. All trial data are synthetic. Finch and Heron are fictional. The calculator has no learned component. It gives a checkable answer for each policy on this fixed set of ten issues.

With one attempt and an 80% pass requirement, Finch high passes eight issues for 80 cents. Allow one retry and Finch low passes eight for 42 cents. At 90% with retries, Heron low wins. A tight deadline can leave no qualifying setting. The calculator charges failed work, stops after success, counts each issue once, keeps ties and rejects unmatched issue sets.

## Proposed Halo experiment

Train Muse Glimmer as an analyst of coding runs. The hard part is translating an engineer's goal into the right measurement. Let SQLite calculate exact totals. When logs lack the necessary comparison, the analyst should identify the missing evidence. Keep the calculator as a baseline for policies already expressed in structured form.

| Change one thing | What a careless answer misses |
|---|---|
| First attempt versus one retry | Counts attempts as separate issues or ignores retry costs |
| Cheapest qualifying setting versus lowest cost per solved issue | Changes the denominator or drops failures |
| Passing tests versus accepted changes | Treats a green test run as an accepted patch |
| Per-attempt timeout versus total task deadline | Resets the clock on retry |
| Matched issues versus different task mixes | Attributes differences in task difficulty to the model |

Generate matched databases with simple cases where a wrong query passes and harder cases where it fails. Include ties, no feasible setting, and missing comparisons. Keep each scenario and its variations together. Hold out schema designs, task families and phrasing. Compare original Glimmer, ordinary Halo SFT and paired Halo SFT with matched supervision across three seeds. Use identical prompts at evaluation. Score both questions together across every fixture database. Report wrong recommendations, invalid queries, unsupported recommendations, unnecessary clarifications and cost above the cheapest qualifying option separately.

## What real recommendations require

A historical leaderboard can describe past runs. To recommend a setting for a future issue, restrict inputs to information available before the attempt. Compare a routing policy against fixed low, fixed high and the best fixed setting chosen on development data. Evaluate on unseen repositories with a paired run for every candidate setting. Report cost per resolved issue, success and latency together, with uncertainty grouped by repository. Keep the agent harness, tests, tool permissions and retry limits fixed. Record exact model versions, effort settings, prices and dates.

Use public, licensed tasks or explicitly approved logs with issue text and code removed. Never infer how an untried model would have performed from a single logged attempt. Synthetic examples demonstrate the measurement method and cannot establish a real provider ranking.
