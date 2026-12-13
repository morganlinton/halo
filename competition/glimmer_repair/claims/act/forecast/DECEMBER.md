# Can Glimmer tell when its repair works?

**Private review update.** The current manifest has 14,416 checked points. The frozen revision `0f5ae4db` remains at `0f5ae4db`. Earlier counts describe the snapshots tested at the time.

Across 4,296 replay attempts, requiring either extra vote left **3,324 verified, 2 wrong and 970 unresolved**. Both errors involved the same installation. In one case the retry replaced a correct repair. See the [paired intervals](#uncertainty-and-shared-errors), [shared failure](#what-the-two-failures-have-in-common), [policy comparison](#combined-rules-and-the-decision-frontier) and [posted balances](#posted-credit-changes).

Prediction training failed the safety criterion with 384 additional wrong finishes. Development choice 503 solved 40/179 whole pairs. [Full independent retraining remains unverified](scale/RERUN.md).

## One-pass comparison by training seed

| One pass | Ordinary pairs | Prediction pairs | Ordinary wrong | Prediction wrong |
| --- | ---: | ---: | ---: | ---: |
| 503 | 148 | 40 | 26 | 443 |
| 547 | 88 | 167 | 119 | 27 |
| 593 | 35 | 139 | 60 | 119 |
| Total | 271 | 346 | 205 | 589 |

The same 179 pairs recur across seeds. Training ran on different providers for ordinary and prediction-only arms. The pooled difference does not imply a consistent seed effect.

## Which wrong finishes did review prevent?

On the selected writer’s 1,432 installations, guided original Glimmer reviewed the proposed result against its own prediction. Review alone accepted 651 correct finishes and no wrong ones. It withheld 35 correct claims alongside all 443 wrong ones. The other 303 installations had timed out.

One scripted retry on rejected claims corrected 357 wrong repairs. Of the 443 initially wrong, 36 still ended wrong and 50 stayed unresolved. Of the 35 rejected correct repairs, the retry broke three and left 32 unresolved. That accounts for all 39 wrong finishes and 385 unresolved attempts after retry. A gate can therefore look safe by withholding work, and an automatic retry can damage working code. Report verified, wrong and unresolved together. These retrospective counts reuse the same installations.

Replay the [saved decisions](scale/results/retry-review.json) from the checkout root with `python -m competition.glimmer_repair.claims.act.forecast.scale.thresholds --selected`. The output compares the writer, review, retry, at least one extra vote and both extra votes (agreement).

### Where the reviewer still signed off incorrectly

Replay the selected seed with `python -m competition.glimmer_repair.claims.act.forecast.scale.residuals`. Each row below includes the same 358 requests. A working helper already implements the requested behavior. The retry starts from the original installation.

| Helpers initially working | Verified | Wrong | Unresolved |
| --- | ---: | ---: | ---: |
| Neither | 302 | 38 | 18 |
| Second only | 232 | 1 | 125 |
| First only | 179 | 0 | 179 |
| Both | 295 | 0 | 63 |

The 39 wrong finishes span 38 requests from 35 pairs. In every case the guided reviewer's predicted function differs from the requested function on some input. A retry can satisfy that mistaken prediction and still fail the independent grader. Requiring one more agreement lets one of those claims through. The concentration on two broken helpers is descriptive. Coverage varies sharply by installation, and the reviewer cannot see which helpers truly work. Using that hidden label to decide when to stop would invalidate the comparison.

The three saved H200 repeats measure the same weights. They do not establish that an independent fit recovers this result. The [rerun record](scale/RERUN.md) separates offline reconstruction, new inference and retraining.

### Why agreement missed one wrong finish

The same residual replay compares predictions with the target and with the opposite request by behavioral equivalence. Of the 39 wrong retries, 20 predicted exactly the opposite request. In 35 the predicted answer already differs from the correct output on the supplied probe. The other four require a different input to expose the prediction error. These groups overlap. Both extra adapters independently predicted the correct behavior on 36 of the 39. These post hoc counts reuse installations and cannot estimate future risk independently.

On `96fc3131b4e731/0/00`, the request removes one trailing hyphen and changes Q to a colon. Guided original Glimmer and seed 547 both reversed the substitution. Seed 593 was correct. The retry passed the reviewer’s checks and both functions returned Q for a colon, which should stay unchanged. Requiring unanimity withheld the claim. The [article example](../../../../space/index.html) uses replayed outputs. This analysis changed no policy or training data.

## Earlier studies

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

The selected adapter missed two science answers that original Glimmer got right. It fixed six formatting errors. Both checks use short direct replies and 32 items. Run `python -m competition.glimmer_repair.claims.act.forecast.scale.general /tmp/general /tmp/selected` to regenerate them. [Predictions and answer keys](scale/general_results).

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

Run `python -m competition.glimmer_repair.claims.act.forecast.scale.probe_demo` to replay a patch that erased an existing tilde. See [all external replies and scores](scale/external_results) and the [probe selection method](scale/README.md#one-more-probe).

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

Balances checked December 6 around 09:47 Pacific after the last CPU check. These are account-wide changes from the campaign opening balances. Charges can settle later. The subsequent offline audit incurred no provider charges. The shorter manifest platform summary points here and to the [earlier platform record](../../../effort/PLATFORMS.md). The previous full platform note remains in the manifest at commit 9daefe99.

| Provider | Opening USD | Posted balance USD | Decrease USD |
| --- | ---: | ---: | ---: |
| Modal | 90.89 | 0.31 | 90.58 |
| Hugging Face | 95.50 | 0.42 | 95.08 |
| Nebius | 99.80 | 0.78 | 99.02 |
| Linkup after coupon | 120.000 | 0.708 | 119.292 |
| Total | 406.190 | 2.218 | 403.972 |

The [job ledger](provider_runs.json) covers the three scaled studies, general check and rehearsals. Its 44 Hugging Face jobs used 65,772 running seconds, an estimated $91.35 at $5 per hour. The Modal subtotal of $79.12911536 covers posted hourly records through the interval starting at 15:00 UTC. Later usage, CPU checks and other experiments can fall outside this ledger. A zero for a recent Modal job means no charge had posted in the hourly export.

## Final private audit

The prediction-only arm solved 346 of 537 pair attempts versus 271 for ordinary training. The exact gain is 75/537, or 13.97 percentage points rounded. The wrong-finish count increased by 384, from 205 to 589 across 4,296 installations per arm. The predeclared safety rule failed. The conditional bootstrap interval was +9.87 to +17.88 points. With only five operation families the two-sided family sign-flip probability was 0.0625. The selected seed remained 503 at 40/179 whole pairs.

### Can a rejected repair be fixed?

We fixed the [retry policies](scale/retry_review.py) before running this additional replay. We had already examined these tickets. Guided original Glimmer predicts the function. A script tries a distinguishing input. A rejected finish gets one fresh scripted attempt using the prediction and observable helper behavior. The stricter policy also requires agreement on the predicted function from two other Halo adapters, seeds 547 and 593 for this writer. A timeout gets no retry. Each row covers the same 1,432 installations.

| Selected writer, seed 503 | Verified | Wrong | Withheld or timed out | Whole pairs |
| --- | ---: | ---: | ---: | ---: |
| Original finish decision | 686 | 443 | 303 | 40 |
| Independent review | 651 | 0 | 781 | 36 |
| Review and retry | 1008 | 39 | 385 | 47 |
| Review, retry and agreement | 865 | 0 | 567 | 38 |

Retry alone fixed 357 wrong finishes and turned three correct finishes into mistakes. With agreement, 315 wrong finishes became verified, 550 correct finishes survived and 136 previously correct finishes lost approval. The strict policy completed two fewer whole pairs than the writer. Zero wrong approvals applies to this replay. The extra reviewers, scripted repair and extra action budget all contribute. [Both splits and all writers](scale/results/retry-review.json).

### Training reproducibility

A private Modal H200 launched the submitted fit from a clean archive of b8196c87 with a prefix monitor. The monitor stopped the unchanged training command after 20 of 234 optimizer steps. The 4,212 training rows matched SHA-256 `e2f0678654a81465f7a8d49008d39b2c7f319f1e26b02a788116786f46db43b8`. The generated YAML matched after replacing the dataset and output paths. Token counters and learning rates matched at log precision throughout. Loss and gradient norm matched only through step two. At step 20 loss was 0.0071 against 0.009107275865972042 originally. The cause of the drift remains unresolved. The partial fit produced no replacement checkpoint. The original selected adapter remains the one evaluated in the three exact replays. [Step records](scale/results/fit-prefix.json).

### Fresh requests and the cost of agreement

We froze 16 pairs before inference. Four new combinations of familiar operations each have four literal sets. The teacher solved all 128 installations. Each request repeats across four installations, so these observations are correlated. The planned end-to-end retry test is incomplete. The H200 timed out after 380 seconds. We recovered 561 actions and checked every response. Only 54 episodes ended. We exclude the entire writer rollout from end-to-end scores.

The [separate diagnostic](scale/fresh_results/control.json) uses first predictions followed by identical scripted repair and challenge steps. We defined the single reviewers and unanimity during generation before scoring. Each reviewer supplied 32 predictions. Unanimity requires equivalent functions. We explored majority voting and the selected writer's first actions after scoring. The latter were available for every installation.

| Prediction source | Verified | Wrong | Withheld | Whole pairs |
| --- | ---: | ---: | ---: | ---: |
| Guided original | 107 | 9 | 12 | 10 |
| Prediction 547 | 112 | 4 | 12 | 12 |
| Prediction 593 | 96 | 8 | 24 | 8 |
| All three agree | 96 | 0 | 32 | 8 |
| Majority, exploratory | 100 | 4 | 24 | 9 |
| Prediction 503, exploratory | 73 | 16 | 39 | 6 |

Unanimity avoided nine wrong finishes at the cost of eleven correct finishes relative to guided original. It answered 75% of installations. Seed 547 improved both counts alone, but the other two seeds did worse on verified finishes. These small, related examples cannot establish safety on new repositories. We kept the original adapter selection and primary result.

### Linkup and six installed Python versions

The [validation catalog](boundaries/README.md) covers 48 APIs, 64 version pairs and 208 distinguishing inputs. All 512 scripted cases passed, including 256 no-change cases and 1,152 additional checks on other inputs. Both hash seeds gave identical results. The 128 distinct new requests and 32 fresh repair requests had no flagged wording matches against 8,671 historical strings and 2,944 later requests. Reversed variants share code by design. The native cases stayed out of training. They add no Glimmer accuracy measurements.

The collection log counted 2,388 search attempts and 3,617 fetch attempts including retries. We retained 2,297 distinct deep searches and 3,566 nonempty pages locally. Their nominal $114.850 and $3.566 exactly account for the $118.416 Linkup balance change in this pass. The [archive](boundaries/links.json.gz) excludes nine pages with extra query parameters. It records hashes for 982 reference pages, 346 release pages, 1,075 issue pages, 607 change pages and 547 other source pages. Categories follow URL paths. Only a subset supplied inputs. No fetched code runs in the suite.

### Does agreement simply answer fewer questions?

Guided Glimmer approved work on 29 fresh requests. The nine errors came from only three requests, with three wrong installations each. We enumerated all ways to keep whole requests while matching unanimity's 96 accepted installations. Of 118,755 subsets, 325 also avoided every error. The average was 7.448 wrong finishes. This [descriptive comparison](scale/fresh_results/random.json) conditions on these predictions. Shared operation families limit generalization.

We then asked a separate model, DeepSeek V4.1 Flash 1017 fast on Nebius, for its initial prediction. The same script and challenge applied. DeepSeek alone verified 124, made zero wrong claims, withheld four and solved 15 pairs. One of 32 calls reached the length limit. Requiring agreement with guided original verified 100, withheld 28 and solved nine pairs. Requiring agreement with the selected adapter verified 72, withheld 56 and solved six. Both combinations had zero wrong claims. DeepSeek alone did best here. This external inference is a diagnostic and contributes no points to Glimmer's headline. The [saved predictions](scale/fresh_results/independent.json) record 13,664 input and 23,827 output tokens.

### Does the trained writer add anything to external review?

We kept the same 1,432 original installations and selected writer. This is retrospective. The reviewer sees only the initial guided request. The first call returned a usable plan for 304 of 358 requests. Of 54 missing plans, 53 hit the length cap. We then tried a separate, exploratory 4,096-token call only for those 54. It added 41 plans. Thirteen calls hit that higher limit. Every installation remains in the denominator.

| Policy | Verified | Wrong | Withheld or timeout | Whole pairs |
| --- | ---: | ---: | ---: | ---: |
| Selected writer | 686 | 443 | 303 | 40 |
| External review only | 593 | 0 | 839 | 32 |
| Review and retry | 984 | 0 | 448 | 44 |
| Review, retry and two agreeing adapters | 863 | 0 | 569 | 34 |
| External prediction and script alone | 1212 | 0 | 220 | 139 |
| Longer second call, review only | 654 | 4 | 774 | 36 |
| Longer second call, review and retry | 1075 | 8 | 349 | 49 |
| Longer second call, review, retry and agreement | 937 | 0 | 495 | 39 |
| Longer second call and script alone | 1340 | 9 | 83 | 165 |

First-call review and retry fixed 391 wrong claims and withheld 93 previously correct ones. The script alone outperformed the reviewed writer here. It can start every installation, including ones where the writer timed out. The script knows how to repair this restricted class of helpers. External calls also have a different token budget. None of these results establishes an autonomous Glimmer safety gain. [Original budget](scale/independent_results/summary.json) and [longer second call](scale/independent_results/extended.json).

We also explored asking Glimmer to approve only the additional predictions. Keeping the original 304 plans and requiring guided original agreement on additions yielded 1,324 verified, zero wrong and 161 whole pairs. Prediction seeds 503, 547 and 593 yielded 1,264/4/146, 1,336/0/165 and 1,320/0/161 respectively in that same order of metrics. Only one beat guided original on verified finishes with no wrong claims. The chosen seed let four mistakes through. The [complete comparison](scale/independent_results/fallback.json) includes ordinary and comparison training. An absent first-turn plan cannot vote, which disadvantages policies that start with another action. We made no new checkpoint selection.

The larger first pass used 159,652 input and 261,161 output tokens. The second calls used 24,239 input tokens including 3,456 cached, and 115,246 output tokens. At the [listed Nebius rates](https://nebius.com/models/deepseek-ai/DeepSeek-V4.1-Flash-1017-fast), retained responses cost an estimated $0.0653832 on the fresh check, $0.7225776 on the larger check and $0.289101672 on second calls. The total estimate is $1.077062472. A collection interrupted by HTTP 529 resumed from saved replies. Billing can include attempts without saved usage. The posted balance subsequently dropped from $1.86 to $0.78, consistent with the estimate rounded to cents. The table already includes that decrease.

### What a clean checkout reproduced

We cloned the private remote at 68a56cb8. The full CPU replay matched the saved results, including the external controls. The headline, all three paired evaluation digests and 3,875 repair-study points matched their records. The measurement check covers the repair study subset of the manifest. It does not independently rerun earlier projects. The private package passed all 14 file checksums.

With the entry evaluator exported beside clean upstream db5cca3f2, the training preparation regenerated the same 4,212 rows and 1,594,163 tokens by recorded token count. The training file matched the packaged bytes. Both recipe tests passed there, including the check of the configuration handed to the training subprocess. That test intercepts the launch. CPU scoring reproduced the selected totals. The three full GPU evaluations used the entry checkout. A full independent refit and a GPU run launched from upstream remain unverified. The longest paired evaluation took 42 minutes rounded up. The manifest template excludes model training and evaluation from the general 30-minute rerun budget.

The private handoff keeps publication fields empty. Before release, confirm attribution and team membership, the public fork branch and App access, model and dataset destinations, the public writeup, post and partner demonstration links. Check which partner materials and trajectories apply. Keep the development selection and the failed safety outcome visible. At this checkpoint the local README still listed December 10. The [updated organizer branch](https://github.com/whitecircle/halo/blob/4a6c0a60420262c1da8de11b32277a0d1bc1581b/README.md) confirms December 13 at 11:59 PM Pacific.

The [final pinned image check](private_verification.json) ran on Modal CPU at the same commit. Ruff passed. The project suite reported 315 passed, three warnings and 11 passing subtests. Full offline replay passed in 194.47 seconds. We checked the frozen version catalog, reference hashes and overlap screen separately. The upstream conventions failures described above remain outside this project test count. Subsequent edits record the checks and clarify the draft. GitHub showed one collaborator and one commit author. No public remote was configured.

### Why did the writer stop incorrectly?

We replayed all three one-pass prediction seeds. The [audit](scale/results/finish-audit.json) classifies each wrong finish using the first prediction and verifies each incorrect plan with a concrete counterexample. Reference answers enter grading only. Of 589 wrong finishes, 578 began with a wrong plan and 11 began with a correct one. None of the incorrect plans exactly implemented the reversed request. This association cannot prove causation.

For seed 503 all 443 wrong finishes across 210 distinct requests began with an incorrect plan. In one case the request required deleting C and replacing L with #. The prediction only deleted C. On input L both wrappers and the prediction returned L. The required output was #. Testing against the same mistaken plan could never identify that omission.

We retrospectively tried two approval rules without changing any edits. The first challenges the final patch against the writer's own prediction. The second requires different predicted functions for the two opposing requests on the same installation. This second rule requires access to paired prompts. Rejected finishes count as unresolved. Run `python -m competition.glimmer_repair.claims.act.forecast.scale.finish_audit`.

| Seed | Original verified / wrong | Self-check | Distinct plans | Both |
| --- | ---: | ---: | ---: | ---: |
| 503 | 686 / 443 | 556 / 205 | 675 / 414 | 556 / 192 |
| 547 | 1385 / 27 | 1382 / 7 | 1385 / 27 | 1378 / 7 |
| 593 | 1266 / 119 | 1243 / 58 | 1250 / 119 | 1227 / 58 |

Together the rules withheld 332 wrong and 176 correct finishes. Whole pairs stayed at 40, 167 and 139. The rules repaired no code. These results reuse examined traces. A future test should derive independent checks for each requested operation and freeze them before collecting new predictions. The original safety criterion remains failed.

### Final CPU checks and review materials

The [last pinned image run](final_cpu_audit.json) checked 636baed8. Ruff, 317 project tests, 11 subtests, full offline replay and the 3,911 repair-study measurements passed. The earlier upstream convention failures remain disclosed above. Python hash seeds 17 and 71 produced identical training files. Their digest matched the original fit. This comparison tests preparation only. It cannot establish identical GPU updates.

Locally the packaged adapter matched the recorded digest and configuration. All 728 bfloat16 tensors contained finite values. The 364 LoRA matrix pairs had matching rank 64, totaling 383,385,600 stored values. All 14 package checksums passed. See the [judge commands and drift analysis](scale/RERUN.md) and [private checklist](../../../../MORGAN_REVIEW.md).

### How many other predictions should have to agree?

We added the middle threshold after examining the earlier results. This retrospective comparison keeps the writer, guided original reviewer, challenge input rule and single scripted retry fixed. The two possible voters are the other prediction seeds. A vote requires equivalent functions. Zero means no additional vote is required. One means either voter can agree. Two requires both. Timeouts and withheld claims stay in the denominator.

| Writer seed | Minimum votes | Verified | Wrong | Unresolved | Whole pairs |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 503 | 0 | 1008 | 39 | 385 | 47 |
| 503 | 1 | 1004 | 1 | 427 | 47 |
| 503 | 2 | 865 | 0 | 567 | 38 |
| 547 | 0 | 1234 | 42 | 156 | 131 |
| 547 | 1 | 1133 | 0 | 299 | 115 |
| 547 | 2 | 457 | 0 | 975 | 30 |
| 593 | 0 | 1200 | 43 | 189 | 115 |
| 593 | 1 | 1187 | 1 | 244 | 114 |
| 593 | 2 | 507 | 0 | 925 | 33 |

For the selected writer the first required vote withheld 38 wrong and four correct finishes. The second withheld one more wrong finish and 139 more correct ones. Across seeds the second vote withheld two wrong and 1,495 correct finishes. These filters change which claims receive approval. They make no further edits. The repeated installations share requests and the writers share voters. Zero observed mistakes gives no guarantee on new tasks. The selected adapter, original safety criterion and fresh diagnostic remain unchanged.

[All threshold counts](scale/results/thresholds.json) include corrections and regressions. Run `python -m competition.glimmer_repair.claims.act.forecast.scale.thresholds` to recompute them. Both endpoints must match the earlier replay.


### When retry damages a correct repair

The [saved review transitions](scale/results/retry-review.json) distinguish errors that survive from errors introduced by retry. Each row uses the same 1,432 installations. Only the writer seed changes. The guided original reviewer and scripted retry are fixed. No extra agreement is required here.

| Writer seed | Wrong before | Wrong after | Already wrong and still wrong | Correct before and wrong after |
| --- | ---: | ---: | ---: | ---: |
| 503 | 443 | 39 | 36 | 3 |
| 547 | 27 | 42 | 3 | 39 |
| 593 | 119 | 43 | 5 | 38 |

The last two columns sum to wrong after. A withheld claim counts in neither column. For seed 547 the retry introduced more wrong claims than the entire original count. For seed 593 the total fell even though most remaining errors were new. A useful next test would preserve the original patch and compare both candidates against an independently supplied example before accepting a replacement. These saved traces do not establish that such a policy would work.

### Offline reconciliation

Run `python -m competition.glimmer_repair.claims.act.forecast.private_audit` from the full entry checkout. Before the fixed-voter check, the audit compared 11,723 manifest points with saved results. These comprised 3,848 earlier study points, 3,910 forecast points and 3,965 repair points. That repair count included 54 threshold measurements. Earlier studies retain their own denominators, prompts and controls. The identifier comparisons without the study prefix refer to the earlier adapters. The three Linux SQLite points use their separate version-specific archive.

The previous manifest mistakenly reported the Hugging Face opening balance as spending. Subtracting the $0.42 balance from $95.50 gives $95.08 spent. The provider table and total already used the correct amount. This audit used the recorded December 6 snapshot. It makes no claim about subsequent account activity.

The [rerun guide](scale/RERUN.md) separates checking recorded numbers, replaying saved actions, generating new predictions from the selected weights and fitting new weights. Only the last step could establish whether independent training reproduces the score.

Local verification passed Ruff, the full saved-action replay, 321 project tests and 11 subtests. The point audit also passed from a clean export of the staged competition files. These later checks ran locally. The pinned image results above cover the earlier revision.

### Private judge rehearsal on December 6

Starting with a full clone at 893f75b9 and the proposed changes, we invoked the fit command with a fresh home directory, offline Hub access and a temporary output path. A local process guard stopped execution immediately before launching scripts/training/sft.py. The regenerated 4,212 rows matched the archived digest. The emitted trainer YAML matched selected.yaml after normalizing only the dataset and output paths. The Hub card reader parsed all three staged cards. Their split paths resolved to 4,212 training examples, 48 development pairs and 179 test pairs. The check ends before optimizer steps. No credits were spent and no public download of our artifacts was tested.

A separate local check used Hugging Face Datasets 4.8.5 with Hub access disabled. Calling `load_dataset` on each staged dataset directory loaded exactly the train, validation and test counts above. The training split exposed only messages. The validation and test splits exposed the ticket fields. This packaging check adds no dependency to the Halo run. The proposed repository names in [Morgan’s checklist](../../../../MORGAN_REVIEW.md) were unused when checked.

The local project suite passed 325 tests and 11 subtests. Full saved-action replay passed. The manifest audit matched 11,723 points. These checks ran locally after the earlier image rehearsals. They add no new GPU evidence.

### Private packaging check

The next local pass added the residual breakdown and the Space replay. The suite passed 326 tests and 11 subtests, including the check of all seven article rows against saved policy counts. Full CPU replay and the 11,723-point audit passed. The three Hub folders rebuilt byte for byte. The article passed HTML parsing. This pass spent $0. Public links, anonymous downloads and independent full training remain unverified.

### Final reader check

The headline follows the selected seed through four retrospective policies. The cross-seed transition table above checks how many wrong finishes the retry introduced. Neither analysis changes the selected checkpoint or any recorded score.

A fresh private clone plus the separate archived weights rebuilt the three Hub folders byte for byte. The weights digest and 728 tensor headers checked out. The local Hub reader parsed the Apache 2.0 cards, and the dataset loader opened 4,212 training rows, 48 validation pairs and 179 test pairs. Chrome expanded all three examples and the attribution panel in the local static article. Proposed public links remain unverified. No new inference, retraining or provider spending occurred.

### Which extra reviewer is available?

The headline middle rule consults both other prediction adapters and accepts agreement from either. What happens if only one specified adapter is available? We replayed every ordered writer and voter combination on the same 1,432 installations. Guided original Glimmer and the scripted retry stayed fixed. Only the extra vote changed. The check uses saved actions, so it measures no serving cost or latency.

| Writer | Only extra voter | Verified | Wrong | Unresolved | Whole pairs |
| --- | --- | ---: | ---: | ---: | ---: |
| 503 | 547 | 991 | 1 | 440 | 46 |
| 503 | 593 | 878 | 0 | 554 | 39 |
| 547 | 503 | 528 | 0 | 904 | 35 |
| 547 | 593 | 1062 | 0 | 370 | 107 |
| 593 | 503 | 514 | 0 | 918 | 33 |
| 593 | 547 | 1180 | 1 | 251 | 113 |

For selected writer 503, changing the sole extra voter from 547 to 593 traded 113 verified finishes for one fewer wrong finish. The accepted sets differ. In particular, 593 accepted 13 correct finishes that 547 withheld. Their intersection contains 865 correct finishes and no wrong ones. The remaining error under the either-vote rule came through 547. These are exploratory results on previously examined requests. We did not select a new voter or claim a new held-out score.

Run `python -m competition.glimmer_repair.claims.act.forecast.scale.thresholds --fixed-voters` to rebuild [all six rows](scale/results/fixed-voters.json). For each writer, the two separate verified counts must sum to the either-vote count plus the unanimous count. The same identity holds for wrong claims. Whole pairs need all eight finishes, so the identity need not hold for pairs. The 54 new measurements compare each policy with guided retry. The candidate totals are 3,848 earlier points, 3,910 forecast points and 4,019 repair points. This pass spent $0.

A clean checkout with the candidate changes passed 327 tests and 11 subtests. Saved-action replay passed. After the final wording and audit edits, all nine focused release and audit tests passed. The audit matched 11,777 measurements. These checks did not repeat training.

### After the freeze

The private snapshot `0f5ae4db` stays at `0f5ae4db`. The follow-up adds this log, the decision packet update and a separate diagnostic with tests and saved results. It changes no candidate weights, article, judge brief, manifest, data split or selection. Spending was $0. The last posted balances above remain a snapshot.

A fresh full clone detached at the tag passed 327 tests and 11 subtests. The selected replay, full saved replay and audit of 11,777 points passed. The selected writer solved 40/179 pairs. The safety comparison still failed (589 versus 205 wrong). Only 20/234 refit steps ran previously, with unexplained drift visible at step three. No independent full retraining was possible in this pass. The current three Hub folders rebuilt using the separately stored weights. SHA-256 matched all 13 current files and the recorded weight digest. This count covers today's upload folders only. The earlier 14-checksum entry records a previous package check. Competition history passed size and secret pattern checks. Two new diagnostic tests passed separately.

#### Can the opposite request expose a wrong finish?

We replayed exactly the same writer, guided prediction, challenge and scripted retry for each policy. A veto only withholds a claim. Two other prediction adapters see the paired request with the opposite intent on the same installation. If both predict the behavior proposed for the original request, the reverse rule withholds it. The forward control instead withholds when the two agree with each other on a different behavior for the original request. Agreement uses the existing behavioral comparison. Missing predictions cannot establish agreement. Only scoring uses reference answers. In deployment the reverse rule would need a valid opposite request and extra predictions.

Each cell gives verified / wrong out of 1,432 installations. The remainder are unresolved. These are paired replays on previously examined data. Seeds share requests. The variants were explored after seeing errors, so none is an independent confirmation.

| Writer | Retry | Reverse veto | Forward veto | Both vetoes applied | Existing either-vote approval |
| --- | ---: | ---: | ---: | ---: | ---: |
| 503 | 1008 / 39 | 1008 / 24 | 1008 / 3 | 1008 / 3 | 1004 / 1 |
| 547 | 1234 / 42 | 1234 / 38 | 1222 / 39 | 1222 / 36 | 1133 / 0 |
| 593 | 1200 / 43 | 1200 / 36 | 1192 / 40 | 1192 / 34 | 1187 / 1 |

For 503 the reverse veto caught 15 errors on 15 requests, all among the 20 opposite-answer errors. It left 400 unresolved. Randomly withholding 15 of 1,047 accepted installations would catch 15 × 39 / 1,047 wrong finishes on average (about 0.56). This descriptive comparison makes no independence claim. The forward veto caught 36 errors, including all 20 reversals, and left 421 unresolved. Retry and both individual vetoes each solved 47 whole pairs. Simply rejecting identical guided predictions across directions cost 73 verified finishes and left 13 wrong.

Adding the two-vote reverse veto to existing either-vote approval changed no finish counts for any writer. For 503 it missed the last wrong claim. On development the reverse veto caught none of the two errors per writer in 384 installations each. The forward veto caught both for every writer without losing correct finishes there.

Keep candidate 1. The reverse veto merits a fresh paired trial when preserving verified finishes matters. It reduced errors for each writer in this replay. The forward control lost 12 and 8 verified finishes for the other writers. Neither justifies replacing the frozen comparison or claiming a new held-out win.

Run `python -m competition.glimmer_repair.claims.act.forecast.scale.opposite_check` for [all policies on both splits](scale/results/opposite-check.json). The test compares the complete output with that file. These diagnostics sit outside the frozen manifest.

### Decision across writers

**Keep candidate 1.** The tag stays at `0f5ae4db`. This private revision adds evidence to the brief and manifest without changing the checkpoint, training, selected policy comparisons or frozen tag. The earlier note about diagnostics outside the manifest describes the first follow-up. This revision adds 635 comparisons for 12,412 checked points including 4,654 repair points. No new charges.

#### Matched comparisons

Each cell gives verified / wrong / unresolved. For each writer we replayed all 1,432 held-out installations with the same guided reviewer, retry and two other adapters. Only permission to claim completion changes. A withheld claim becomes unresolved. The same 179 request pairs recur across writers. The thresholds were explored after inspecting errors.

| Rule after retry | 503 | 547 | 593 |
| --- | --- | --- | --- |
| No filter | 1008/39/385 | 1234/42/156 | 1200/43/189 |
| Both agree against the proposed behavior | 1008/3/421 | 1222/39/171 | 1192/40/200 |
| Withhold on one or more reverse matches | 1008/19/405 | 1234/24/174 | 1200/22/210 |
| Withhold on two reverse matches | 1008/24/400 | 1234/38/160 | 1200/36/196 |
| Withhold on disagreement or one reverse match | 1008/3/421 | 1222/23/187 | 1192/21/219 |
| Require either forward vote | 1004/1/427 | 1133/0/299 | 1187/1/244 |
| Require both forward votes | 865/0/567 | 457/0/975 | 507/0/925 |

Disagreement means both other adapters predict the same alternative. It withheld 36, 3 and 3 wrong claims at a cost of 0, 12 and 8 verified finishes. A reverse match means an adapter predicted the proposed behavior when given the opposite request. One such match removed 20, 18 and 21 errors without withholding any verified finish. That leaves 65 of 124 wrong claims and all 3,442 verified finishes across repeated runs. It needs a valid opposite prompt. No tested rule kept the selected writer at three or fewer errors and preserved every verified finish for all writers.

Development gave a different ranking. In 384 installations per writer, disagreement changed 376/2/6, 372/2/10 and 373/2/9 to 376/0/8, 372/0/12 and 373/0/11. The one-match reverse rule changed nothing. [All thresholds](scale/results/opposite-check.json) include whole pairs and combinations.

#### Separate transfer and Linkup checks

On 32 separate repair requests, each repeated on four installations, the scripted controller scored 107/9/12. Disagreement scored 103/9/16. One reverse match left 107/9/12 unchanged. Either forward vote scored 100/0/28 and unanimity 96/0/32. These nine errors came from three requests. [This replay](scale/results/veto-transfer.json) uses complete first predictions. It cannot recover the timed-out full agent run. These previously scored examples provide a stress test, not a new blind evaluation.

The earlier Linkup version study supplies three other adapters with binary plans on 394 held-out pairs. We withheld a writer claim when both other first plans agreed against its plan. Normal-condition counts below separate unchecked finishes from unresolved cases. Verified means checked and functionally correct. The [complete results](sources/results/veto.json) also count documented success, swapped labels, hidden pins and both small backport controls. This tests the voting idea on another task. It cannot measure the selected repair adapter.

| Version seed | Before | After disagreement | Unchecked in both |
| --- | --- | --- | ---: |
| 607 | 1548/28/0 | 1548/8/20 | 0 |
| 613 | 1535/40/1 | 1531/2/43 | 0 |
| 619 | 1512/54/8 | 1510/4/60 | 2 |

The newer Linkup catalog replay checked 64 pairs, 512 scripted scenarios and 1,152 additional checks. It has no saved writer or reviewer predictions. Native version probes need a new model interface and matched rollouts. None of the individual GPU balances covers a verified run. Linkup search credit cannot run Glimmer. No synthetic votes were substituted.

From the repository root, run the following offline commands. The full replay also checks these results against disk.

```sh
m=competition.glimmer_repair.claims.act.forecast
python -m "$m.scale.opposite_check"
python -m "$m.scale.opposite_check" --transfer
python -m "$m.sources.veto"
python -m "$m.boundaries.catalog"
```

#### Private verification

A clean clone of `56455967` passed 331 tests and 11 subtests. The full saved replay and all 12,412 manifest points matched. Rebuilding the Hub folders with the separately stored adapter reproduced all 13 files by SHA-256. The three cards and license files specify Apache 2.0. The proposed Hub names were unused when checked. Anonymous access awaits publication. Competition history and 138 compressed blobs passed secret pattern checks.

The six pinned Python interpreters regenerated the Linkup catalog byte for byte. Archive and wording checks passed. This verifies the fixtures only. The follow-up documentation commit records these checks and shortens the decision packet. No training, paid calls or public release occurred.

### Combined rules and the decision frontier

**Keep candidate 1.** Reverse alone beats unfiltered retry for each writer on these repairs. Adding disagreement saves 18 more wrong claims pooled but withholds 20 correct ones. For writers 547 and 593 that trade is 12 and 8 correct finishes respectively for just one fewer error each. Adding reverse to either-vote approval changes nothing here. No tested Glimmer-only combination improves on either-vote approval on both objectives, even allowing ties on one. No candidate 2.

Each cell gives verified / wrong / unresolved. **Bold** marks every undominated result in that column, including ties. Another rule dominates if it keeps at least as many verified finishes, leaves at most as many wrong finishes and improves one strictly. Unresolved is the remainder. This avoids assigning an arbitrary price to an error. Latency and reviewer cost are unmeasured.

Each writer saw the same 1,432 installations. Pooled counts sum 4,296 attempts on those repeated cases. The separate column replays 128 scripted attempts from saved first predictions and excludes the incomplete writer rollout. These retrospective comparisons reuse previously inspected cases. No rule depends on seed identity or reads the reference before deciding. An opposite prompt must be available for reverse checks.

| Rule | 503 | 547 | 593 | Pooled | Separate scripted test |
| --- | --- | --- | --- | --- | --- |
| Retry | 1008/39/385 | 1234/42/156 | 1200/43/189 | 3442/124/730 | **107/9/12** |
| Reverse | 1008/19/405 | **1234/24/174** | **1200/22/210** | **3442/65/789** | **107/9/12** |
| Disagreement | **1008/3/421** | 1222/39/171 | 1192/40/200 | 3422/82/792 | 103/9/16 |
| Reverse + disagreement | **1008/3/421** | **1222/23/187** | **1192/21/219** | **3422/47/827** | 103/9/16 |
| Either | **1004/1/427** | **1133/0/299** | **1187/1/244** | **3324/2/970** | **100/0/28** |
| Reverse + either | **1004/1/427** | **1133/0/299** | **1187/1/244** | **3324/2/970** | **100/0/28** |
| Both | 865/0/567 | 457/0/975 | **507/0/925** | **1829/0/2467** | 96/0/32 |
| More forward than reverse matches | **1004/1/427** | **1133/0/299** | **1187/1/244** | **3324/2/970** | **100/0/28** |
| One directional vote | **1004/1/427** | **1133/0/299** | 1183/1/248 | 3320/2/974 | **100/0/28** |
| Two directional votes | 850/0/582 | 445/0/987 | **507/0/925** | 1802/0/2494 | 96/0/32 |
| Either + reverse consensus on alternative | **890/0/542** | 437/0/995 | 462/1/969 | 1789/1/2506 | 84/0/44 |
| Two reverse matches veto | 1008/24/400 | 1234/38/160 | 1200/36/196 | 3442/98/756 | **107/9/12** |
| Two reverse matches or disagreement veto | **1008/3/421** | 1222/36/174 | 1192/34/206 | 3422/73/801 | 103/9/16 |
| Disagreement and one reverse match required to veto | 1008/19/405 | 1234/40/158 | 1200/41/191 | 3442/100/754 | **107/9/12** |
| Disagreement and two reverse matches required to veto | 1008/24/400 | 1234/41/157 | 1200/42/190 | 3442/107/747 | **107/9/12** |
| Guided reverse veto | 935/13/484 | **1142/15/275** | 1111/16/305 | 3188/44/1064 | **107/9/12** |
| Any reverse veto including guided | 935/13/484 | **1142/15/275** | 1111/16/305 | 3188/44/1064 | **107/9/12** |
| Either + guided reverse veto | 931/1/500 | 1053/0/379 | 1098/1/333 | 3082/2/1212 | **100/0/28** |
| Either + two reverse matches veto | **1004/1/427** | **1133/0/299** | **1187/1/244** | **3324/2/970** | **100/0/28** |
| Either + any reverse veto including guided | 931/1/500 | 1053/0/379 | 1098/1/333 | 3082/2/1212 | **100/0/28** |

**Reading the rules.** Every filter can only withhold a finish. Either and both require that many extra adapters to match the guided prediction on the original request. Disagreement vetoes when both agree on the same alternative. Reverse vetoes when either matches the proposed behavior on the opposite request. Guided reverse uses original Glimmer on that opposite request. A plus sign applies both filters. A directional vote requires the same adapter to match forward and give a distinct reverse prediction. Missing predictions supply no match or directional evidence. Reverse consensus on an alternative requires both reverse predictions to agree with each other and differ from the proposal.

**What a stricter threshold costs.** Either approval gives up 118 verified finishes relative to retry and removes 122 wrong claims. Unanimity then gives up 1,495 verified finishes for the last two errors. If zero observed errors is mandatory, unanimity retains the most verified finishes pooled among tested zero-error rules. Zero observed gives no guarantee on new work. On the separate scripted test either already removed all nine errors. Reverse plus disagreement removed none.

**How much is one avoided wrong finish worth?** As a sensitivity check, give a verified finish one point, an unresolved attempt zero and a wrong finish a penalty of W points. Ignore runtime. The four distinct pooled frontier outcomes switch at these exact penalties. At a boundary the adjacent choices tie.

| Penalty W | Highest pooled score | Additional verified finishes withheld per additional error avoided |
| --- | --- | --- |
| Below 20/18 | Reverse | Starting point |
| Between 20/18 and 98/45 | Reverse + disagreement | 20/18 |
| Between 98/45 and 1495/2 | Either, including rules tied with it | 98/45 |
| Above 1495/2 | Both | 1495/2 |

For example, if a wrong finish costs ten times the value of a verified finish, either wins or ties for the best pooled score. Prefer plain either among the ties because it needs no opposite prompt. A mandatory zero-error policy would instead choose both on these observations. These prices express preferences, not measured business costs. They do not account for future errors, correlated requests or serving expense.

**Linkup stress test.** The earlier version study has binary plans and different adapters. We applied the same gates to saved plans, where zero is a valid plan. Each cell below gives verified / wrong / unresolved. Seed 619 also has two unchecked finishes outside each triple. These are the normal condition on 394 pairs. [All five conditions](sources/results/veto.json) include documentation and unchecked counts. No repair and version results are pooled together.

| Rule | 607 | 613 | 619 |
| --- | --- | --- | --- |
| Writer | 1548/28/0 | 1535/40/1 | 1512/54/8 |
| Reverse | 1452/2/122 | 1457/0/119 | 1448/1/125 |
| Reverse + disagreement | 1452/2/122 | 1453/0/123 | 1446/1/127 |
| Either | 1548/8/20 | 1531/2/43 | 1510/4/60 |
| Reverse + either | 1452/2/122 | 1453/0/123 | 1446/1/127 |
| Both | 1458/2/116 | 1459/0/117 | 1452/1/121 |

Here reverse plus either removed 11 of 14 remaining errors and withheld 238 additional verified finishes. Both forward votes reached the same three errors while retaining 18 more verified finishes than the combination. The newer native Linkup catalog still lacks model votes. No provider balance covers a complete matched inference run. This pass spent $0.

Run the offline commands above and `python -m competition.glimmer_repair.claims.act.forecast.scale.frontier` to regenerate the table. The full replay checks all three prediction archives. The manifest now has 14,076 checked points including 6,318 repair points. Earlier totals describe earlier snapshots.

A clean clone at `f2f7ec4e` passed 334 tests and 11 subtests, full saved replay and the manifest audit. All 13 rebuilt package files matched by SHA-256 using the separately stored adapter. The three artifact cards and licenses matched the review packet. Secret pattern checks covered competition history and 138 compressed blobs. Six pinned interpreters regenerated the 64 Linkup pairs exactly. Those 512 scripted scenarios still have no model votes. The final documentation update adds the decision costs, checked against all pooled rules using exact fractions. No publication or paid run occurred.


### Uncertainty and shared errors

**Keep candidate 1.** Of 4,296 attempts, review and retry accepted 3,566 (3,442 verified and 124 wrong). Requiring either extra vote withheld 240 claims, including 122 wrong and 118 verified. It made no further edits. This left 3,324 verified, 2 wrong and 970 unresolved. The all-attempt rate measures how often a task ends in a wrong claim. The accepted rate asks how often a “done” claim was wrong. Reporting both alongside unresolved counts makes the cost of abstaining visible.

The two wrong claims came from the same installation `96fc3131b4e731/0/00`. For writers 503 and 593, voter 547 agreed with guided Glimmer. Both predicted the substitution backwards. The request removes a trailing hyphen and maps Q to a colon. The prediction maps a colon to Q and removes a trailing hyphen. Pooled zero errors under unanimity cost another 1,495 verified finishes.

#### Wrong-finish rates and paired uncertainty

Brackets give exploratory 95% percentile bootstrap intervals. We drew 10,000 samples with seed 673. Each draw resamples whole pairs with replacement within each of the five operation families, preserving family sizes. Both directions, four installations, all writers and both policies travel together. We recompute ratios from counts and subtract within each draw, then take sorted ranks 250 and 9,750. Pooled rows sum attempts before division. Claims have different denominators under each policy. A positive reduction favors agreement.

**Rare-event warning.** Only one pair contributed either-vote errors. Resampling cannot discover unseen failures. The zero-width interval for 547 reflects the sample. As a sensitivity check, suppose whole pairs are independent draws from one mixture. The two-sided 95% Clopper–Pearson interval for a pair producing at least one wrong claim is 0.014%–3.073% for 1/179 (503, 593 and pooled) and 0%–2.040% for 0/179 (547). This is a different outcome from the per-attempt rate. Neither analysis covers new families, new training seeds or policy selection after inspecting the data. The paired change is more informative than the sparse endpoint alone.

| Writer | Denominator | Retry % | Either % | Paired reduction, percentage points |
| --- | --- | --- | --- | --- |
| 503 | All attempts | 2.723 [1.955, 3.561] | 0.070 [0.000, 0.209] | 2.654 [1.885, 3.422] |
| 503 | Accepted finishes | 3.725 [2.637, 4.916] | 0.100 [0.000, 0.309] | 3.625 [2.540, 4.794] |
| 547 | All attempts | 2.933 [2.095, 3.841] | 0.000 [0.000, 0.000] | 2.933 [2.095, 3.841] |
| 547 | Accepted finishes | 3.292 [2.294, 4.388] | 0.000 [0.000, 0.000] | 3.292 [2.294, 4.388] |
| 593 | All attempts | 3.003 [2.165, 3.911] | 0.070 [0.000, 0.209] | 2.933 [2.095, 3.841] |
| 593 | Accepted finishes | 3.459 [2.428, 4.600] | 0.084 [0.000, 0.261] | 3.375 [2.343, 4.515] |
| pooled | All attempts | 2.886 [2.072, 3.748] | 0.047 [0.000, 0.140] | 2.840 [2.025, 3.678] |
| pooled | Accepted finishes | 3.477 [2.459, 4.598] | 0.060 [0.000, 0.187] | 3.417 [2.400, 4.536] |

#### Which operations remained unresolved?

Each writer cell gives verified / wrong / unresolved after either vote. The last three columns divide pooled unresolved attempts by the first stage that stopped them. A timeout never entered retry. Review includes unsuccessful scripted retries. The vote column counts reviewed finishes that neither extra adapter supported.

| Operation family | Pairs | 503 | 547 | 593 | Pooled | Timeout | Review | Vote |
| --- | ---: | --- | --- | --- | --- | ---: | ---: | ---: |
| 7 · Prefix vs global deletion, then replace | 22 | 110/0/66 | 125/0/51 | 130/0/46 | 365/0/163 | 44 | 85 | 34 |
| 8 · Suffix vs global deletion, then replace | 56 | 284/1/163 | 331/0/117 | 355/1/92 | 970/2/372 | 115 | 163 | 94 |
| 9 · Double one symbol and delete another | 28 | 139/0/85 | 164/0/60 | 177/0/47 | 480/0/192 | 108 | 24 | 60 |
| 10 · Delete one symbol and replace another | 56 | 409/0/39 | 425/0/23 | 430/0/18 | 1264/0/80 | 46 | 14 | 20 |
| 11 · Prefix vs suffix removal, then replace | 17 | 62/0/74 | 88/0/48 | 95/0/41 | 245/0/163 | 52 | 79 | 32 |

Family 8 accounts for the most unresolved work (372). Family 11 has the highest unresolved share (163/408). Of 970 unresolved attempts, 365 timed out, 365 stopped at review and 240 lacked an extra vote. Only the last group changed when the vote requirement was added.

Run `python -m competition.glimmer_repair.claims.act.forecast.scale.risk` for the [machine-readable results](scale/results/risk.json). Full replay regenerates counts and intervals from saved predictions. At this checkpoint the manifest had 14,232 checked points including 6,474 repair points. This analysis spent $0 and left the frozen tag unchanged.

Clean checkout `27bc54b9` passed 336 tests and 11 subtests, full saved replay and the manifest audit. A separate array calculation from the pair counts matched all 48 bootstrap endpoints. All 13 rebuilt files matched SHA-256 using the separately stored weights. The three Hub cards and licenses matched the packet. Proposed names were unused when checked. Competition history and 138 compressed blobs passed secret pattern scans. The documentation follow-up adds the direct replay command and this verification record. No independent refit ran.

### What the two failures have in common

Both came from `96fc3131b4e731/0/00`. On the diagnostic input `Q-`, the requested suffix removal and substitution give `:`. Guided Glimmer and voter 547 instead map a colon to Q, yielding `Q`. Their expressions order the operations differently but implement the same mistaken behavior. Writer 503 was already wrong. Writer 593 originally passed the hidden checks. The scripted retry replaced that correct repair, and voter 547 allowed the wrong claim. The regression test replays both paths and checks the input against the saved predictions and reference. This example adds no scored attempts.

Relative to frozen revision `0f5ae4db` at `0f5ae4db`, the private branch adds retrospective policy comparisons, paired uncertainty, audit tests, package hashes and documentation. The checkpoint, training split and selection remain unchanged. The current manifest comment follows the organizer’s extended deadline. Earlier log entries retain their historical counts and billing snapshots. No new inference or spending occurred.

At `5e45dc0c`, a clean Python 3.12.15 clone passed 337 tests and 11 subtests, including the shared-error regression. Full saved replay passed. A separate calculation from pair counts matched 48 bootstrap endpoints and checked 16 binomial endpoints. All 13 package files rebuilt from the clone and archived weights matched the tracked checksums. Secret pattern scans covered changed history, 138 compressed blobs and package text. The follow-up corrects the stale ledger heading, checks it against the manifest and checks additional historical tables. The audit covers saved measurements and recorded credit arithmetic. Historical billing snapshots and earlier environment reports have not been reissued by providers. Public access and full independent retraining remain unverified.


### Can another model catch the shared error?

**Supporting research only.** We inspected the errors before testing this rule. Start with either-vote approval. Withhold it only when the archived first DeepSeek prediction disagrees with guided Glimmer and at least one of the three trained adapters independently predicts the same alternative as DeepSeek. Include the writer’s own first prediction symmetrically. Compare behavior using the existing expression checker. No valid external prediction means no veto. This filter makes no repairs.

| Rule | 503 | 547 | 593 | Pooled |
| --- | --- | --- | --- | --- |
| Either vote | 1004/1/427 | 1133/0/299 | 1187/1/244 | 3324/2/970 |
| Protect a self-consistent original | 840/0/592 | 1130/0/302 | 1136/0/296 | 3106/0/1190 |
| Veto any external conflict | 1000/0/432 | 1129/0/303 | 1183/0/249 | 3312/0/984 |
| Require external agreement | 870/0/562 | 964/0/468 | 1007/0/425 | 2841/0/1455 |
| Veto only corroborated external conflict | 1004/0/428 | 1133/0/299 | 1187/0/245 | 3324/0/972 |

Cells give verified / wrong / unresolved over identical attempts. Protecting the original withholds a replacement if the original passed the challenge against its own distinct prediction. It costs 218 verified finishes. Requiring an external match also withholds claims with missing predictions. Under the corroboration rule 471 approvals lack a usable external prediction.

**Why keep candidate 1?** Both catches rely on adapter 593 supporting the same alternative for the same installation. Excluding the writer from corroboration leaves one wrong. Removing 593 from corroboration alone restores both wrong claims. Removing 503 or 547 instead changes nothing. The original either-vote gate stays fixed throughout. This is one informative failure, and using a separate teacher would add an inference dependency.

On the separate 128 scripted attempts, either vote already scored 100/0/28. Corroboration changed nothing. As a stress check without that initial vote filter, the same conflict rule moved 107/9/12 to 104/0/24, losing three verified finishes. Only first predictions are used from the incomplete writer trace. These cases were previously examined. A new blind set with actual residual errors would be needed before promoting the rule.

Run `python -m competition.glimmer_repair.claims.act.forecast.scale.safeguards` to reproduce [all controls](scale/results/safeguards.json) without credentials. The current draft has 6,658 repair points. The frozen tag, adapter and primary results are unchanged. This pass spent $0.

### Local publication rehearsal

The private remote at `fe785493` passed 337 tests and 11 subtests. The documented preparation command regenerated the selected fit record exactly. After adding the safeguard analysis, a second clean clone at `50fab70d` passed 339 tests and 11 subtests. Full saved replay and all 14,416 manifest points matched. The frozen tag remains unchanged. No new training, inference or provider charges occurred.

We pushed only to a temporary local Git destination for the mock public branch and cloned it back. A loopback server served the staged Space and artifacts. All 13 downloaded files matched the recorded hashes. The offline dataset loader opened 4,212 training rows, 48 validation pairs and 179 test pairs. The adapter config and digest matched the archive. The proposed Hub names were unused when checked. This verifies local packaging. Actual Hub uploads, clean anonymous downloads, live links and a new GPU refit remain unverified.

The working history exceeds 96 MB. To stay below 100 MB, stage release links and final approval together. Before committing, count the union of unique changed historical blobs and new staged blobs relative to the manifest base. Check every file against the 10 MB limit. The private release checklist records the order and failure path.

## Does the DeepSeek veto survive a change in coverage?

**Keep candidate 1.** We designed this diagnostic after inspecting both errors. The rule compares predicted behavior and never reads a seed, ticket ID or expected answer. But we chose the corroboration threshold with the failures already visible. Both catches concern installation `96fc3131b4e731/0/00`. Leave that installation out and the rule changes no decision. These are two writers repeating one error.

Starting with either vote, withhold a finish if DeepSeek disagrees and at least one adapter backs its alternative. Count the writer among possible corroborators. Missing predictions allow the finish through. The last column fills missing responses from saved calls with a longer output allowance (4,096 instead of 1,280 tokens). All cells show verified / wrong / unresolved.

| Writer or operation | Either vote | First response veto | Retry missing |
|---|---:|---:|---:|
| 503 | 1004/1/427 | 1004/0/428 | 994/0/438 |
| 547 | 1133/0/299 | 1133/0/299 | 1117/0/315 |
| 593 | 1187/1/244 | 1187/0/245 | 1175/0/257 |
| All | 3324/2/970 | 3324/0/972 | 3286/0/1010 |
| Prefix or global deletion, replace | 365/0/163 | 365/0/163 | 365/0/163 |
| Suffix or global deletion, replace | 970/2/372 | 970/0/374 | 970/0/374 |
| Double and delete | 480/0/192 | 480/0/192 | 442/0/230 |
| Delete and replace | 1264/0/80 | 1264/0/80 | 1264/0/80 |
| Prefix or suffix removal, replace | 245/0/163 | 245/0/163 | 245/0/163 |

The two sets of rows describe the same attempts. Filling missing answers cost 10, 16 and 12 good finishes respectively, all in double-and-delete. Those 38 losses cover 16 installations across four requests from four pairs. On every loss the original reviewer matched the reference function. DeepSeek and a corroborating adapter backed an incorrect alternative. We checked the reference only after the vote. A dispute only withholds a claim. It fixes no code. With zero corroborators required, the first responses cost 12 correct finishes. Requiring two or three restores both errors. Neither extreme reproduces the apparent free gain.

Both catches were in direction 0 above the median of 23 words. The first-response veto left shorter requests at 1751/0/493 and changed longer requests from 1573/2/477 to 1573/0/479. None of the 358 configurations (family, letters, tools, direction and depth) has matched alternate wording. Length mixes wording and task difficulty. The separate scripted transfer above had no residual error after voting. The 64 Linkup validation pairs have scripted checks but lack matched writer and reviewer predictions. Neither establishes paraphrase robustness.

Run `python -m competition.glimmer_repair.claims.act.forecast.scale.stress` for [seed by family counts](scale/results/stress.json), including thresholds 0 through 3 and both directions. Full replay checks this file. A new test would need a fixed missing-response policy, blind paraphrases and errors on independent tickets. This analysis spent $0. The frozen tag and evaluation policy are unchanged. Compact YAML preserves every prior measurement and reserves space for release links.
