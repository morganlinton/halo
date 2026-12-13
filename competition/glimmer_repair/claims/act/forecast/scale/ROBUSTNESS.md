# Does timeout recovery travel across writers?

**Keep candidate 1.** Timeout recovery consistently increased completion in this simulator. It did not reduce wrong finishes. Stricter voting removed two errors on one installation that we had already inspected. Neither result establishes safer behavior on new requests at the original action budget.

Run `python -m competition.glimmer_repair.claims.act.forecast.scale.robustness` offline. Each cell gives verified / wrong / unresolved on the same installations. Whole pairs require eight verified outcomes. Pooled pairs count each writer separately.

| Policy | 503 | 547 | 593 | Pooled | Whole pairs / 537 |
| --- | --- | --- | --- | --- | ---: |
| Writer | 686/443/303 | 1390/27/15 | 1266/119/47 | 3342/589/365 | 346 |
| Review and retry | 1008/39/385 | 1234/42/156 | 1200/43/189 | 3442/124/730 | 293 |
| Either vote | 1004/1/427 | 1133/0/299 | 1187/1/244 | 3324/2/970 | 276 |
| Also retry timeouts | 1238/1/193 | 1144/0/288 | 1232/1/199 | 3614/2/680 | 388 |
| Retry timeouts and require both votes on replacements | 1153/0/279 | 1128/0/304 | 1146/0/286 | 3427/0/869 | 344 |

The original policy gave the script no chance after a timeout. Giving it one attempt recovered 290 of 970 handoffs, including 234 for writer 503. The [cost analysis](../COVERAGE.md) counts 1,617 extra simulator actions. Removing any one family still recovered 198–263 finishes. Across all 15 saved writers (ordinary, prediction and explicit comparison arms), every writer gained verified finishes without additional errors. They reuse the same tickets, guided predictions and seed-matched prediction voters.

At the same retry budget, stricter voting sacrificed 187 verified finishes and 44 whole pairs to withhold two wrong claims. Excluding the entire failed pair, recovery gave 3614/0/658 and strict recovery gave 3427/0/845. The entire observed safety advantage vanished. Even across the other arms, every wrong approval under either vote came from that same pair.

## Separate operations, shorter writer budget

The interrupted transfer job recorded no natural seven-action timeouts among its 54 complete episodes. The other 74 are censored. Four actions is the longest common horizon observed for every unfinished writer. Replaying only those prefixes across 128 installations gave 17/0/111 under either vote, 100/0/28 with recovery and 96/0/32 with strict recovery. Three actions gave identical totals. Starting directly with the script and either vote also gave 100/0/28. These are previously examined requests and simulated early stops. We have no full seven-action transfer score.

For a decisive test, fix the retry allowance and thresholds before collecting independent tickets. Compare with the script alone at the same budget. Measure wrong finishes, handoffs and whole pairs, including every timeout.

## What if the writer stops earlier?

We proposed retrying timeouts after inspecting handoffs and the shared error. The rule uses only a timeout, the original installation, the guided prediction and the usual vote. It contains no exception for a request, family or seed. Its selection and evaluation reuse the same evidence.

Run `python -m competition.glimmer_repair.claims.act.forecast.scale.interruptions`. Each row counts only interrupted attempts. Compare retry with handing all of them off at the same external stop. The prompt always allowed seven actions. These prefixes cannot predict how a writer told about a shorter deadline would adapt.

| Stop after action | Extra verified | Extra wrong | Still unresolved among interrupted |
| --- | ---: | ---: | ---: |
| 1 or 2 | 3592 | 2 | 702 |
| 3 or 4 | 2873 | 2 | 576 |
| 5 | 1382 | 2 | 290 |
| 6 | 1379 | 2 | 290 |
| 7 | 290 | 0 | 75 |

At every earlier stop the fallback admits the same reversed substitution for writers 503 and 593. At seven actions these writers already finished that installation, so the two errors count against candidate 1 before timeout recovery runs. The zero incremental errors at seven depend on which cases time out. Counting the earlier errors again on top of the two at seven would double count them.

Development replay recovered all seven natural timeouts (0, 4 and 3 by seed). We used development for selection. On the separate transfer run, none of 54 complete traces timed out. Of 74 interrupted traces, the frozen fallback would verify 59 and withhold 15 if all timed out. The actual incremental gain at seven is bounded by **0 to 59**. Zero remains possible. This bound uses the saved votes and says nothing about errors in eventual writer finishes.

The 64 Linkup pairs check version behavior with a scripted teacher. They lack matched Glimmer actions and votes. More sources or substitute teachers cannot measure this timeout policy. A prospective test needs disjoint source families, scripted solvability, frozen thresholds, complete writer traces and the same reviewers. Keep candidate 1 pending that test.
