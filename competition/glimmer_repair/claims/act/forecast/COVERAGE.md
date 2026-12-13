# Results log · December 6 · Review and unresolved repairs

**Review caught mistakes that training left behind.** On the selected writer, review and one scripted retry cut wrong finishes from 443 to 39. Requiring either extra vote left one wrong. Requiring both left zero. Across three writers on the same 179 pairs, either vote left **3,324 verified, 2 wrong and 970 unresolved**. Both errors repeated one installation. See the [paired intervals](DECEMBER.md#uncertainty-and-shared-errors), [shared failure](DECEMBER.md#what-the-two-failures-have-in-common), [policy comparison](DECEMBER.md#combined-rules-and-the-decision-frontier) and [posted balances](DECEMBER.md#posted-credit-changes).

Prediction training improved average whole-pair accuracy by 13.97 percentage points but failed the safety criterion with 384 additional wrong finishes. Development choice 503 solved 40/179 whole pairs. [Full independent retraining remains unverified](scale/RERUN.md). Loss and gradient norm diverged at every recorded step from 3 through 20. A full fit and paired comparison would cost roughly $7.51–$7.66 at historical rates. This pass spent $0.

## What happened to unresolved work

Recommend either vote when a human can take the remaining cases. Count a handoff as unresolved even if the hidden checker later shows the patch was correct. A vote never repairs code. These policies replay saved actions on the same 4,296 attempts. The last four rows are post hoc diagnostics. No new ticket, model call or independent trial is implied.

| Policy | Verified | Wrong | Unresolved |
| --- | ---: | ---: | ---: |
| Trained writers alone | 3342 | 589 | 365 |
| Review and retry | 3442 | 124 | 730 |
| **Candidate 1, either vote** | **3324** | **2** | **970** |
| Both votes | 1829 | 0 | 2467 |
| Either vote plus one scripted attempt after timeout | 3614 | 2 | 680 |
| Same timeout extension, skip the vote on timeouts only | 3615 | 7 | 674 |
| Script from the start, no writer or votes | 3711 | 129 | 456 |
| Script from the start, same trained votes | 3592 | 2 | 702 |

**Which errors actually got fixed?** Match each writer attempt to its final decision using the [transition counts](scale/results/thresholds.json) at minimum one vote. Of 589 initially wrong finishes, 476 became verified, 112 were withheld and one remained wrong. Of 3,342 initially correct finishes, 2,848 survived, 493 were withheld and one became wrong. All 365 timeouts stayed open. The net change was 587 fewer wrong finishes, 18 fewer correct finishes and 605 more handoffs. Calling all 587 repairs would overstate the gain.

**Where work stops.** Candidate 1 accepts 3,326/4,296 (77.42%). Of 970 handoffs, 365 attempts timed out before a completion claim, 365 still lacked approval after retry and 240 failed the extra vote. Waiving that vote recovers 118 correct claims but releases 122 wrong ones. Unanimity withholds another 1,495 correct finishes to prevent two errors. Neither rule guarantees safety.

| Request family | Attempts | Timeout | Retry unresolved | Vote withheld | Total open |
| --- | ---: | ---: | ---: | ---: | ---: |
| Prefix or global deletion, replace | 528 | 44 | 85 | 34 | 163 |
| Suffix or global deletion, replace | 1344 | 115 | 163 | 94 | 372 |
| Double and delete | 672 | 108 | 24 | 60 | 192 |
| Delete and replace | 1344 | 46 | 14 | 20 | 80 |
| Prefix or suffix removal, replace | 408 | 52 | 79 | 32 | 163 |

Suffix versus global deletion accounts for the most handoffs (372/970). Prefix versus suffix has the highest rate (163/408). Writer 503 accounts for 303 of 365 timeouts. Send ambiguous direction and scope to human review first.

**Cost per verified finish.** The [Modal ledger](provider_runs.json) records $7.33258327 for three writer rollouts and one guided rollout. Dividing by 3,324 verified finishes gives about $0.00221 each. Including the three fits gives $20.65419937, or $0.00621 each. This allocates shared experiment costs over repeated installations. It excludes data generation, development, local replay and human review. It is not a live serving quote. The action and vote counts below describe marginal work more directly.

**One more vote.** Simulate asking the higher-numbered of the two other seeds first, then ask the second only after a miss. Of 445 first-vote misses, the second clears 205 (46.1%), including 204 correct and one wrong. That costs 445/204 = 2.18 extra predictions per additional correct finish without caching. In reverse order it clears 1,292 of 1,532 misses, including 1,291 correct and one wrong (1.19 per additional correct finish). Either order ends at the same 970 handoffs. These are intermediate misses among the 3,566 review approvals. There is no unused third vote on the final 970. The higher-first order uses fewer votes overall (4,011 versus 5,098). This ordering comparison is retrospective.

**One more repair.** The original script gets one chance on 975 rejected claims. Before voting it returns 487 correct and 123 wrong, leaving 365 unresolved. After voting, 476 correct and two wrong survive. The script used 4,200 simulator actions, or 8.82 per accepted correct retry. Repeating this deterministic script with identical inputs cannot rescue an already failed retry.

Timeouts never got that chance. In a separate replay, restart each timeout once from the untouched installation with the saved guided prediction, the same challenge and either vote. This recovers **290/365 timeouts**, or **29.90% of all 970 handoffs**, across 121 distinct pairs. No additional wrong finish appears. Gains by writer are 234/303, 11/15 and 45/47 for 503, 547 and 593. Without the votes on these attempts, the script adds 291 correct and five wrong. The voted extension spends 1,617 simulator actions and checks 592 cached votes, averaging 5.58 actions and 2.04 vote checks per recovery. No live marginal dollar cost or latency was measured. Model hosting, prediction generation and human review would add cost.

**What earned the gain?** Hold guided predictions and the repair script fixed. With no trained writer, adding the same trained votes blocks 127 wrong and 119 correct finishes. The no-vote row repeats the same guided outputs across the three voter assignments. It contains only 1,432 distinct installations. With votes fixed, starting with the trained writer and extending timeouts adds only 22 verified finishes over starting with the script. The writer path takes 23,135 writer actions plus 4,200 retry and 1,617 timeout actions versus 20,217 scripted actions. These counts exclude review inference. The strongest evidence supports trained predictions as a check. It does not isolate training from extra inference or establish an advantage over every prompted reviewer. Keep the timeout extension exploratory until tested on fresh tasks with the extra budget fixed in advance.

Run `python -m competition.glimmer_repair.claims.act.forecast.scale.coverage` for [counts by writer, family and installation](scale/results/coverage.json). Full replay recomputes them. Reference behavior grades outcomes only after the decisions. The original candidate, checkpoint and manifest measurements stay fixed. The [independent run instructions](scale/RERUN.md#regenerate-the-reviewer-system) explain how to score new traces separately. See the [earlier results and spending log](DECEMBER.md).

## Selected writer and secondary checks

We tested a [DeepSeek veto](DECEMBER.md#does-the-deepseek-veto-survive-a-change-in-coverage) after seeing both errors. It withheld both, but both catches depended on adapter 593 and one installation. Longer retries blocked 38 correct finishes. We kept either vote.

### Selected writer · 443 → 39 → 1 → 0 wrong finishes

| Retrospective policy, 1,432 installations | Verified | Wrong | Unresolved |
| --- | ---: | ---: | ---: |
| Selected writer | 686 | 443 | 303 |
| Guided review and scripted retry | 1008 | 39 | 385 |
| Require at least one of two other adapters to agree | 1004 | 1 | 427 |
| Require both to agree | 865 | 0 | 567 |
| Guided review alone | 651 | 0 | 781 |
| DeepSeek review and retry | 984 | 0 | 448 |
| DeepSeek and script alone | 1212 | 0 | 220 |

Retrying fixed 357 wrong repairs but broke 3 correct ones. Unanimity withheld the last error and 139 more correct finishes. Unresolved includes timeouts and withheld claims. DeepSeek used one prediction and scripted repair. Allowing a second call with Glimmer approval verified 1,336 finishes with zero wrong.

All 39 wrong retries followed wrong predictions. Both helpers needed repair in 38. In 20 the reviewer predicted exactly the opposite request. [Replay an example](../../../../space/index.html). A [disagreement filter](DECEMBER.md#combined-rules-and-the-decision-frontier) left 1,008 verified, 3 wrong and 421 unresolved.

### What training achieved

We chose seed 503 on development data. It solved 40/179 held-out pairs. A whole pair requires verified finishes for both requests on all four installations. Original Glimmer timed out throughout. Guided original with scripted actions solved 134 pairs. All 443 wrong finishes from the selected writer began with a wrong prediction.

**Prediction failed our safety criterion.** Across three seeds it solved 346 versus 271 of 537 pair attempts against ordinary training (+13.97 percentage points), with **384 more wrong finishes** (589 versus 205 across 4,296 installations per arm). Our primary experiment added explicit comparison labels and solved 144/537. For seed 547, review and retry increased wrong finishes from 27 to 42.

**Limits.** ARC-Easy fell from 32/32 to 30/32. On 16 fresh pairs with scripted repair, agreement cut errors from 9 to 0 and cost 11 verified finishes (107 to 96). The fresh agent run timed out after 54 of 128 episodes. We report no full score. Linkup informed 64 Python version pairs. The scripted teacher passed 512 cases. Glimmer has no score there.

## Require both votes on replacement repairs

**Exploratory only.** Both remaining wrong claims followed a scripted replacement. We noticed that before choosing this rule. Keep either vote when the original patch passes review. Require both extra votes whenever the script supplies the patch. Neither the writer identity nor the expected answer enters that decision.

Cells show verified / wrong / unresolved on the same held-out attempts. The first three rows leave timed-out writers unresolved. The last three allow one scripted attempt from the untouched installation after timeout. All other checks stay fixed.

| Policy | 503 | 547 | 593 | Pooled |
| --- | ---: | ---: | ---: | ---: |
| Either | 1004/1/427 | 1133/0/299 | 1187/1/244 | 3324/2/970 |
| Both on replacements | 964/0/468 | 1121/0/311 | 1125/0/307 | 3210/0/1086 |
| Both throughout | 865/0/567 | 457/0/975 | 507/0/925 | 1829/0/2467 |
| Either, retry timeouts | 1238/1/193 | 1144/0/288 | 1232/1/199 | 3614/2/680 |
| Both on replacements, retry timeouts | 1153/0/279 | 1128/0/304 | 1146/0/286 | 3427/0/869 |
| Both throughout, retry timeouts | 1054/0/378 | 464/0/968 | 528/0/904 | 2046/0/2250 |

At fixed effort the stricter replacement rule withheld 114 correct finishes to catch two errors. Allowing timeout repairs then recovered 217 correct finishes. The combination gained 103 correct finishes over candidate 1 overall, but lost five for writer 547 and 41 for writer 593. Against the equally funded timeout control it sacrificed 187 correct finishes. On development all three thresholds tied at 1121/0/31, or 1128/0/24 with timeout repairs. Development therefore provides no independent evidence for choosing the stricter threshold.

Both catches repeat the same request and installation. Zero observed errors cannot establish safety. Keep candidate 1 as the headline. A future comparison should fix the retry budget and vote rule before collecting independent replacement errors. Run `python -m competition.glimmer_repair.claims.act.forecast.scale.retry_votes` for both splits. This diagnostic used saved predictions and spent $0.
