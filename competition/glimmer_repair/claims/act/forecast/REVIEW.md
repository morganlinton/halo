# Can a second Glimmer check another agent's work?

This is a retrospective study on known tasks. Freeze this protocol before aggregating the new cross-model scores. No additional model calls. The reviewer receives the request and starter interface, including the example input. Its first action predates any tool feedback. We use the program adapter of the same seed. The actual reviewer is a combination of that saved prediction and a deterministic test runner.

Review every DONE from direct, comparison and text prediction, across all three seeds on the five visible conditions, then separately on both dependency conditions at seed 137. Preserve timeouts. Use the first predicted program only. Require a passing final CHECK. Treat a missing plan or unavailable check as a withheld finish. Never read hidden labels, installed source or grading examples to decide.

Compare three nested checks. First run both final tools on the supplied input. Then add the fixed adjacent, boundary and single-character probes. Finally extract nonempty string literals from the plan and try each twice, at either end of a string and in its middle. On the dependency suite only, also require the already defined character consistency check. Deduplicate inputs. Score a finish only if both tools match the prediction on every required input.

As a negative control, exchange opposite requests' predictions on the reversal suite while keeping the submitted code fixed. The stronger check should lose useful finishes when the proposed intent changes. Report retained wrong stops and retained correct checked finishes at each stage against independent all-string equivalence. A withheld finish earns no repair credit. Count repeated installations and seeds as correlated attempts. This diagnostic cannot establish that training a second model beats a prompted original or that the checker works on arbitrary code.

## First results and follow-up protocol

The full check retained 15 of 158 wrong stops and all 1,945 verified finishes in the earlier conditions. All 15 misses were text-prediction attempts. On changed dependencies it retained zero of 69 wrong stops and 106 of 113 verified finishes. Swapping the request on the reversal suite retained six wrong stops and none of the 264 verified finishes.

Freeze two follow-ups before scoring them. First substitute the reloaded original Glimmer first action for the reviewer's, with the previously defined alias parser for both models. Count unavailable plans as withholding. Use that one original prediction across the three actor seeds. Keep the same dependent cases, tools and decision rules. Second, after the full check, try inserting a plan literal into itself at each internal boundary. This targets the known repeated deletion bug. Report it as a separate post hoc check. Leave the first results intact.

## The same checker with original and trained Glimmer

The first protocol is in commit 24498b33. Commit 8bc25f52 records the follow-up before scoring. Both reviewers receive the same syntax normalization in this comparison. Each row counts attempts on the other three agents' saved code. Lower is better for wrong stops retained. Higher is better for verified finishes retained.

| Conditions | Reviewer | Usable plans | Wrong stops retained | Verified retained | Wrong retained after overlap probes |
|---|---|---:|---:|---:|---:|
| Earlier visible | Original | 2,088/2,160 | 15/158 | 1,845/1,945 | 0 |
| Earlier visible | Trained | 2,160/2,160 | 15/158 | 1,945/1,945 | 0 |
| Changed helpers | Original | 192/192 | 0/69 | 113/113 | 0 |
| Changed helpers | Trained | 192/192 | 0/69 | 106/113 | 0 |

The extra overlap probes preserved the verified counts. We designed those probes after seeing the repeated deletion failures. They demonstrate a way to reproduce known bugs. The earlier test repeats 240 installations across nine actor checkpoints. The helper test repeats 64 across three actors, with eight working controls shared across conditions. Original predictions repeat across seeds. The benefit depends on the requests and includes syntax compliance. On the harder tickets, trained Glimmer's colon prediction sometimes required a preceding Z. This caused the checker to reject working code.

Recompute from the checkout with the commands below. The saved outputs include every seed, reversed controls, timeouts and probe counts.

```sh
m=competition.glimmer_repair.claims.act.forecast
python -m "$m.review"
python -m "$m.review" --control base
python -m "$m.review" --control trained
```
