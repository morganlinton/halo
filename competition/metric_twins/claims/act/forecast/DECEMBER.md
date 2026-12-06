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
