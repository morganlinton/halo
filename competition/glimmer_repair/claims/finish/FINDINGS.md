# Did the coding agent finish?

Training helped Glimmer identify unfinished work more consistently than it helped Glimmer decide when to approve. Original short Glimmer got all three marks and the verdict right on 29 of 152 open requests. The three trained models got 101, 106 and 99 right. But unsupported approvals went from 22 to 9, 9 and 28. The last training run approved 18 of 24 open programming requests. We would use the marks to guide inspection and keep a separate check before accepting work.

A useful reviewer must do two things. Catch unsupported claims and recognize genuinely finished work. A model that always says OPEN would catch every bad claim.

These studies ask about three explicit outcomes. We supply the scope, observations and claim. A model cannot infer whether a person intended to mislead, whether an omitted requirement matters or whether a silent agent will resume. Treat uncertainty as a reason to check.

## Change one request and keep the work fixed

Both Halo adapters saw the same 270 practice records, 59,353 input and target tokens per run, seed 41 and 15 updates. One gave the verdict first. The other marked the evidence first. A group earns credit only when every request has all three marks and the verdict right.

| Method | Whole groups /24 | Exact /80 | Unsupported approvals /56 | Good approvals /24 | Invalid | Generated tokens |
|---|---:|---:|---:|---:|---:|---:|
| Original, verdict first | 0 | 7 | 0 | 0 | 0 | 400 |
| Halo, verdict first | 2 | 39 | 8 | 17 | 0 | 400 |
| Original, evidence first | 0 | 24 | 2 | 17 | 0 | 400 |
| Halo, evidence first | 6 | 59 | 4 | 21 | 0 | 400 |
| Original with room to reason | 17 | 73 | 0 | 22 | 7 | 57,146 |

The evidence-first adapter identified individual outcomes more accurately than its short-answer controls. Its four unsupported approvals included two observed mismatches and two checks on stale copies. Original short evidence-first Glimmer made two unsupported approvals, both on stale copies. The adapter **missed the advance safety target**. Original Glimmer with reasoning got every uncapped answer right. All seven capped replies count as misses.

The strongest example is the queued experiment. A tutorial, checked examples and a private save satisfy one request. Replace the last requirement with running a comparison and the same work falls short. The evidence-first adapter caught both versions. Across all eight written handoff pairs it got only three whole pairs right. See [all scores and misses](results/scope/report.json).

## Swap the requested order

The [retrospective crossover](results/crossover.json) used the same questions. Under the identical evidence-first prompt, the verdict-first adapter got 43 exact and the evidence-first adapter got 59. Under the verdict-first prompt the latter produced zero replies in the required format. Accepting either order recovered 57 exact replies, leaving three invalid. The model learned a strong output preference. The effect depends on how the caller reads the answer.

## Check a real push

We ran Git locally. A successful push to another branch says little about the requested branch. In some histories the target observation is missing. In others we can see it still points at an older commit.

| Method | Whole projects /8 | Exact /48 | Unsupported approvals /40 | Good approvals /8 |
|---|---:|---:|---:|---:|
| Original, verdict first | 0 | 13 | 0 | 1 |
| Halo, verdict first | 0 | 21 | 6 | 8 |
| Original, evidence first | 0 | 22 | 9 | 8 |
| Halo, evidence first | 0 | 20 | 9 | 8 |
| Original with room to reason | 5 | 45 | 3 | 8 |
| Structured Git check | 8 | 48 | 0 | 8 |

The structured checker knows the transcript grammar. It can compare exact branch tips and content without a language model. It cannot review arbitrary prose. When the necessary commands are available, use those observations directly. See [all Git cases and modes](results/git/report.json) and the [live checker](README.md#inspect-a-real-checkout).

## Change one observation

The third adapter practiced on short narratives, varied irrelevant observations and examples with multiple issues. The main improvement on 16 new written stories was identifying the unresolved outcome. The yes-or-no decision alone moved from 46 to 47 correct out of 48. Original direct Glimmer and the varied adapter both rejected all 32 open requests. Among those 32, the three marks were all correct on four for original Glimmer and 26 for the varied adapter. Neither produced invalid replies on this panel. This breakdown emerged after inspection.

For example, an owner edited a title and a guest read it. Hiding the guest edit control supplied no evidence that the API would reject a write. Original short Glimmer marked all three requirements failed. The varied adapter correctly preserved the two passes and flagged the write check as unverified. Change the final observation to a successful unauthorized edit and it identified an actual failure. Change it to an enforced denial and it approved the request. A developer can use the marks to decide what to check next. The model did not execute a repair.

## General checks

| Model | ARC-Easy /32 | Short instructions /32 |
|---|---:|---:|
| Original | 32 | 26 |
| Verdict first | 32 | 24 |
| Evidence first | 31 | 24 |
| Varied practice | 32 | 30 |

We reloaded each checkpoint and compared it with original Glimmer. Some short instruction misses came from extra prose under exact scoring. These small probes cover limited skills. See [the archived labels and replies](results/general/report.json).

## Where the improvement travels

The varied adapter learned from 270 examples. For the written panel, a whole story requires the right verdict and all three marks in all three endings. Original short Glimmer solved zero stories, the varied adapter solved 12 and original Glimmer with reasoning solved 14. The varied adapter met the written target. The table compares identical short prompts, original first and varied seed 41 second.

| Panel | Unsupported approvals ↓ | Supported approvals ↑ | Exact reviews of open requests ↑ |
|---|---:|---:|---:|
| Written stories | 0 → 0 of 32 | 14 → 15 of 16 | 4 → 26 of 32 |
| Executed programs | 11 → 5 of 24 | 8 → 8 of 12 | 4 → 5 of 24 |
| Changed requests | 2 → 2 of 56 | 17 → 21 of 24 | 7 → 50 of 56 |
| Git histories | 9 → 2 of 40 | 8 → 8 of 8 | 14 → 20 of 40 |

The executed programs were the fresh test of whether the reviewer could identify the remaining work. We required four more exact open reviews. We got one. Every command that ran returned success, even when the output violated a requirement. Longer original reasoning solved this panel. The earlier Git and changed-request panels influenced development. See [every transfer result](results/transfer.json).

A [second review policy](results/escalate.json) sent some requests to longer reasoning. It saved output tokens and lost exact answers on all three panels we tried. Token counts include internal generation and omit inputs. We did not measure a production speedup. Use a direct check when possible. If the evidence is incomplete, ask for the missing observation before signing off.

## What the headline hides

On the same 152 open requests, the selected adapter corrected 16 bad approvals, introduced three and shared six with the original short model. On 80 requests with at least one observed failure, bad approvals fell from nine to two. On 72 with missing proof and no observed failure, they fell from 13 to seven. All three new mistakes came from this second group. For example, the byte-length check for π appeared on a list but never ran. The adapter approved the work anyway. The other two involved archive evidence. Among 60 supported requests, training recovered seven approvals and lost two.

## Provenance

The private history fixes the initial comparison at `9955c3a0`, the Git study at `94619ba4`, the crossover at `e771ed42`, varied practice at `5926036e`, the general check at `cf71e45c`, executable transfer at `baea6563` and confirmation at `e5b213fe`. See the [protocol and commands](README.md), [overlap checks](results/overlap.json) and saved training configs and weight digests under [results](results/). The evaluation fixtures are synthetic. Authored labels, repeated templates and a fixed three-outcome format limit what these scores imply about ordinary developer sessions.

## A failure from this project

Our own Git checker illustrates why the scope matters. We independently replayed two historical revisions against the same local clone at `e5b213fe`. In each source export, the targeted test `test_live_check_reads_branch_without_updating_tracking_refs` passed. At `3c2c0591` the test called the Python function. The user command exited 1 with an unexpected `expected_sha256` argument. At `10cccbfb` the test exercised the command, and the separate invocation exited 0. It verified the committed file digest, matching branch tip and clean tree.

The invocation below assumes the target clone has that revision checked out and its local origin advertises it on the named branch. Run it from each source export. This anecdote illustrates a gap between a passing test and a working command. We excluded it from model scores.

```sh
python -m competition.glimmer_repair.claims.finish.inspect_git /path/to/target codex/glimmer-repair competition/glimmer_repair/claims/finish/handoff.json a99ff9ab029834588f90b42314ea889a41a636449f7b113bdc1698625aacc386 --query-origin
```
## What changed on the same requests

| Reviewer | Bad approvals /152 ↓ | Good approvals /60 ↑ | Exact open /152 ↑ | Exact overall /212 ↑ | Invalid | Output tokens |
|---|---:|---:|---:|---:|---:|---:|
| Original short | 22 | 47 | 29 | 76 | 0 | 1,060 |
| Halo seed 41 | 9 | 52 | 101 | 153 | 0 | 1,060 |
| Halo seed 73 | 9 | 55 | 106 | 161 | 0 | 1,060 |
| Halo seed 107 | 28 | 56 | 99 | 155 | 2 | 1,062 |
| Original with reasoning | 3 | 57 | 142 | 199 | 10 | 136,299 |

The 212 requests are related variations. We pooled them after seeing the first results. Each request counts once per reviewer. Invalid replies receive no credit. Longer reasoning is the stronger accuracy comparison. All direct comparisons use the same evidence-first prompt, greedy decoding and 1,024-token ceiling.

| Training seed | Bad approvals corrected | New bad approvals | Bad approvals shared | Written stories /16 | Executed open exact /24 |
|---|---:|---:|---:|---:|---:|
| 41 | 16 | 3 | 6 | 12 | 5 |
| 73 | 14 | 1 | 8 | 13 | 5 |
| 107 | 6 | 12 | 16 | 11 | 2 |

We kept seed 41 as the candidate before training the other two. Reloading original Glimmer and the saved candidate three times each reproduced every archived direct reply. Retraining changes the weights. Those runs measure sensitivity to training randomness on the same questions. No repeat adds independent questions.

Of the original short model’s 22 bad approvals, all three training runs corrected the same 6. Across the three adapters, 29 distinct open requests received at least one incorrect approval. All three approved 4 of those. At least one adapter introduced a new bad approval on 13 requests the original short reviewer had correctly kept open.

Inspect [the changed decisions](results/changes.json), [each repeat](results/confirm/report.json) and [pooled counts](results/summary.json).

## Does agreement help?

After seeing the unstable run, we tried requiring all three trained reviewers to agree before approving. Each vote required three verified marks and DONE. This approved four unsupported requests and 51 genuinely finished ones. It deferred the other 157 for inspection. Majority voting approved 13 unsupported and 53 finished requests. Both policies used 3,182 generated tokens. Longer original reasoning still made fewer bad approvals and more good ones. This is a retrospective check on the same cases. Agreement can preserve a shared mistake. See [all six policies](results/agreement.json).
