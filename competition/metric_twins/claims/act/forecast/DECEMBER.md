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
