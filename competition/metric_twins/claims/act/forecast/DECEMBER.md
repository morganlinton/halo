# Can Glimmer tell when its repair works?

The earlier no-example comparison scored 117 versus 131 verified finishes in 192 attempts. Each experiment below changes the task or interface. Compare arms within a row. A repeated installation or seed adds observations of the same request.

| Experiment | What changed | Evidence |
| --- | --- | --- |
| Changed helpers | The same desired output needs different edits depending on the installed helper. Ordinary training verified 61 of 216 attempts. Varied practice verified 22. | [All seeds](transfer_results/comparison.json) |
| CI policies | The agent chooses an event history to expose a policy bug. Teaching distinguishing examples produced zero documented recoveries across three seeds. Ordinary practice produced two. | [Scores](ci/results/summary.json) and [independent replay](ci/results/crosscheck.json) |
| String repairs | The agent writes Python expressions, tries a probe and decides whether to stop. Both requirements must work on four installations. | [Frozen design and commands](scale/README.md) |
| Version checks | The agent selects a compatibility function or keeps the original, tests it and cites the installed release. | [Source record and commands](sources/README.md) |

## Platforms used

Nebius Token Factory supplied 35 retained batches of string requests. Independent classification and duplicate screening left 646 of 776 proposed pairs. The scripted policy solved all 5,168 installations. We assigned 419 pairs to practice, 48 to development and 179 to final by operation family. The training arms use roughly 1.59 million formatted tokens per pass. [Exact counts](scale/training.json).

Linkup supplied eight Deep playground searches, one direct Standard search, eight direct Deep searches and 30 successful page fetches including a backport check. A separate attempt to fetch the contest terms returned an unsupported content type. [Queries, links and content hashes](sources/references.json) support offline version notes. We used live Inference search. The Training platform access request is pending.

Nebius supplied 16 playground batches of documented changes and five independent reviews. Direct generation recorded 96 responses and 182 review responses from eight model endpoints, totaling 1,150,725 provider-reported tokens. Truncations count toward usage. Timed-out requests and retries can incur additional costs. The [selector](sources/select.py) found 1,046 structurally usable proposals, removed 221 at review and 31 for overlap or length, and verified all four installations for each remaining pair. The 400 practice and 394 test pairs cover disjoint APIs. Many requests describe the same behavior. Six held-out APIs give a better sense of breadth than the raw installation count.

Modal ran the changed-helper and CI studies. For the larger string study, Hugging Face ran the ordinary fits at both doses and the one-pass comparison fits. Modal ran the prediction-only and two-pass comparison fits. For the version study Hugging Face ran the ordinary fits and Modal ran the prediction fits. All use one H200 per fit and the same Halo image. The primary string comparison uses the same provider on both sides. The secondary dose and version comparisons confound provider with arm. See the individual traces, configurations and training states for the exact conditions.

## Reproduction

Use the pinned checkout and Halo image documented in the [forecast recipe](README.md). Training receives practice rows. The training bundles exclude the raw proposal banks and the held-out question files. Saved action streams allow CPU replay. The manifest distinguishes the selected competition artifact from these research comparisons. See the [platform history](../../../effort/PLATFORMS.md) for earlier work.

## Development decision and general check

We picked the first prediction-only seed before reading the larger held-out results. Across the three development runs it made 1 wrong finish in 1,152 attempts. Ordinary made 10 and explicit comparison made 12. These counts pool repeated installations of the same 48 pairs. [Every one-pass run](scale/results/one-pass.json).

The selected adapter missed two science answers that original Glimmer got right. It fixed six formatting errors. Both checks use short direct replies and 32 items. Run `python -m competition.metric_twins.claims.act.forecast.scale.general /tmp/general /tmp/selected` to regenerate them. [Predictions and answer keys](scale/general_results).

A separate [outage study](recovery/README.md) tests retries and honest blocking. Its new quiz uses exact prefix and suffix behavior from PEP 616. Teacher verification exposed an error in the reference implementation for multi-character affixes. We fixed the slice length and verified all installations before model evaluation. Earlier string tickets use single-character affixes.

At 07:21 Pacific on December 6, posted credits had fallen from $90.89 to $39.95 on Modal, $95.50 to $35.25 on Hugging Face and $99.80 to $49.00 on Nebius. Linkup showed $119.124 after starting at $120. These are account deltas. Billing can lag jobs and include retries.

## Primary held-out result

Explicit disagreement labels hurt on average. Ordinary solved 148, 88 and 35 of 179 whole pairs. Comparison solved 14, 28 and 102. The mean paired change was −23.65 percentage points. Resampling tickets within each family gave a 95% interval from −27.37 to −19.93 points. Each family omission still gave a negative mean. With only five families the two-sided family sign-flip probability was 0.1875. One training seed reversed the direction. Across 4,296 installations per arm, wrong finishes rose from 205 to 1,575. These observations share training runs, families and requests.

The [one-character counterexample](scale/README.md#a-passing-test-with-a-one-character-counterexample) shows the failure mechanism. A prediction can omit part of the requirement. Checking the implementation against that prediction can then reinforce the mistake.

## Does an independent prediction catch shared mistakes?

We replayed the same 1,575 wrong and 2,285 verified finishes from the explicit comparison arm. We excluded 436 timeouts from sign-off. Agreement between wrappers let 730 wrong claims through. Requiring agreement with the agent’s first prediction let 585 through and withheld 502 verified finishes. Using a separate prediction from original Glimmer with the syntax guide let 28 wrong claims through and withheld 309 verified finishes. A missing prediction withholds approval. This comparison changes the model and prompt together. It measures filtering on saved trajectories. A flagged task still needs repair.

The [outage study](recovery/README.md) tests a different response to missing evidence. All retry-trained seeds learned to report a persistent outage. A scripted retry did equally well on that condition. After a transient failure, training added 14 verified repairs over the rule across 768 attempts. One seed supplied 13 of those gains.

## Choosing a second input

Eight external models returned 3,072 responses on development requests. We retained malformed and truncated replies in the response counts. The short and long conditions each cover 768 attempts with both helpers broken. Mixed covers 1,536 attempts with one working helper. We froze the extra probe after examining long responses and before scoring mixed. The external models also supplied practice wording. These are related development cases.

In mixed, 314 replies were invalid and 143 valid replies declined to sign off. Of the 1,079 claims, 28 were wrong. Checking the first example against the selected Glimmer prediction caught 10. Reversing the example added zero catches. Searching for a distinguishing input caught the other 18 and retained all 1,051 correct claims. Guided original Glimmer with the same search also caught all 28 but rejected 19 correct claims. The search algorithm contributes to this result. The model predicts a function. The algorithm selects the input and the simulator runs it.

Run `python -m competition.metric_twins.claims.act.forecast.scale.probe_demo` to replay a patch that erased an existing tilde. See [all external replies and scores](scale/external_results) and the [probe selection method](scale/README.md#one-more-probe).

On the harder held-out families the selected predictor often misunderstood the request. The retrospective check using guided original Glimmer on the three prediction-only agents retained 2,955 of 3,342 verified finishes and admitted 1 of 589 wrong ones. The selected predictor with the same check retained 1,590 and admitted 210. These are replay decisions with extra probes. They cannot establish that the agent repaired a rejected patch.

## Training duration changes the answer

Each cell lists seeds 503, 547 and 593 in order. Each seed sees the same 179 pairs and 1,432 installations. A wrong finish counts once per installation. Timeouts and invalid actions appear in the [full scores](scale/results/final.json).

| Practice | Passes | Whole pairs solved | Wrong finishes |
| --- | --- | --- | --- |
| Ordinary | 1 | 148 / 88 / 35 | 26 / 119 / 60 |
| Predict | 1 | 40 / 167 / 139 | 443 / 27 / 119 |
| Predict and compare | 1 | 14 / 28 / 102 | 715 / 634 / 226 |
| Ordinary | 2 | 0 / 21 / 28 | 636 / 592 / 582 |
| Predict and compare | 2 | 171 / 148 / 75 | 17 / 128 / 170 |

Prediction alone gained 13.97 percentage points over ordinary training but admitted 589 wrong finishes against 205. It failed the safety criterion. With two passes, comparison gained 64.25 points over ordinary training and reduced wrong finishes from 1,810 to 315. All three seeds improved. The within-family interval spans 61.63 to 66.85 points. Treating each of five families as a unit gives a two-sided sign-flip probability of 0.0625. Provider varies with arm here. The exploratory comparison against the stronger one-pass ordinary control gains 123 pair successes across seeds but adds 110 wrong finishes and uses twice the practice. These new tickets cannot resolve the earlier no-example result directly.

We retained the development choice. Original Glimmer timed out on all 1,432 installations. The selected adapter verified 686, signed off incorrectly on 443 and timed out on 303. Guided original Glimmer with a scripted controller solved 134 whole pairs. See [controller checks](scale/results/final-checks.json) and [retrospective reviews](scale/results/transfer-check.json). The original model can often predict the requested behavior even when it struggles with the action protocol.

## Can the agent use a release note?

Linkup supplied the source material for the [version study](sources/README.md). On 394 held-out pairs, ordinary training solved 385, 381 and 388 in seed order 607, 613, 619. Prediction solved 379, 373 and 359. Swapping labels yielded 385, 382, 388 against 386, 380, 358. The control with the version hidden prevents documented success by construction. Functional successes out of 1,576 were 1,556, 1,176, 1,295 against 1,186, 1,408, 1,468. On the small backport check only prediction seed 619 solved a whole pair, and it solved just one. Strong scores on typical versions leave a real weakness at patch boundaries. [Every condition](sources/results/test.json).

## Accounting scope

The three studies contain 1,472 pairs, split into 819 practice, 48 development and 605 held-out pairs. Their scripted checks cover 9,112 installations including outage variants. Recovery reuses practice from the string study. We count its new quiz once. API backport diagnostics and external answers are separate. Across the studies Halo trained 27 adapters. We matched formatted token counts within each comparison. The number of supervised answer tokens differs.

The external short, long and mixed Nebius calls reported 3,317,162, 8,047,098 and 14,251,689 tokens respectively. Recovery added 127,970 tokens from 16 generation replies and 48,215 from 14 audits. Two generation replies hit the length cap and yielded no rows. The frozen recovery file contains 14 batches. These totals cover returned usage. Browser calls, failed attempts and other studies can contribute to the account balance changes.

## What an independent check costs

We replayed every saved patch with the same two reviewers. An absent prediction withholds approval. The extra input comes from the public set of possible helper behaviors. A full equivalence check supplies the labels after the decision. The table pools the same tickets across seeds. Each cell gives correct and wrong finishes admitted. The [complete replay](scale/results/transfer-check.json) also reports timeouts, reversals and whole pairs.

| Writer | Before review | Guided original, first input | Guided original, extra input | Selected adapter, extra input |
| --- | --- | --- | --- | --- |
| Ordinary, one pass | 3667 / 205 | 3230 / 8 | 3208 / 5 | 1477 / 76 |
| Prediction, one pass | 3342 / 589 | 2976 / 45 | 2955 / 1 | 1590 / 210 |
| Comparison, two passes | 3750 / 315 | 3372 / 10 | 3348 / 1 | 1583 / 106 |

For the two-pass comparison writer, the extra input blocked nine more wrong claims and withheld 24 more correct finishes. Most of the reduction came from independent prediction on the first input. These figures measure a retrospective approval decision. We did not train on the rejected held-out patches or count rejection as repair.

## Reproduction checks

The [pinned image checks](december_verification.json) cover entry 586decca and upstream db5cca3f2 on Modal CPU. Ruff, recorded study replay and manifest measurement checks passed. Both clean archives produced the same 24 failures and 19 errors in upstream conventions. The first project test run failed one duplicate-screening test because an archive lacks Git history. Restoring the checkout and prior ticket commit 7229a27f gave 307 passing tests and 11 passing subtests in the image. Keep that commit available when rebuilding the quizzes.

The GPU rehearsals use the evaluation code from 4cb7abdb and the same selected weights. Times measure the complete comparison command, including both model evaluations and trace verification. Each repetition measures reproducibility of one checkpoint. It adds no independent tickets or training seeds.

All three [paired rehearsals](scale/repeats) reproduced both original action logs byte for byte. The Hugging Face commands took 2,057 and 2,028 seconds. Modal took 2,500 seconds. The manifest rounds the longest command up to 42 minutes. These timings include model evaluation. CPU replay reads saved actions and needs no model download.

## Posted credit changes

Balances checked December 6 around 08:45 Pacific, with Linkup last checked at 08:30. Nebius displayed an earlier usage refresh. Charges can settle later. These are account-wide changes from the campaign opening balances.

| Provider | Opening USD | Posted balance USD | Decrease USD |
| --- | ---: | ---: | ---: |
| Modal | 90.89 | 1.78 | 89.11 |
| Hugging Face | 95.50 | 0.42 | 95.08 |
| Nebius | 99.80 | 1.86 | 97.94 |
| Linkup after coupon | 120.000 | 119.124 | 0.876 |

The [job ledger](provider_runs.json) covers the three scaled studies, general check and rehearsals. Its 44 Hugging Face jobs used 65,772 running seconds, an estimated $91.35 at $5 per hour. The Modal subtotal of $79.12911536 covers posted hourly records through the interval starting at 15:00 UTC. Later usage, CPU checks and other experiments can fall outside this ledger. A zero for a recent Modal job means no charge had posted in the hourly export.
