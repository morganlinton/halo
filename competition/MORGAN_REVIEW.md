# Morgan’s release checklist

**Candidate 1. Deadline December 13, 2026, 11:59 PM Pacific.** Aim for December 12. Reserve Sunday for fixes.

## Results log · December 6

[Brief](SUBMISSION.md) · [Article](space/index.html) · [X draft](X_DRAFT.md) · [Results](glimmer_repair/claims/act/forecast/COVERAGE.md)

Writer 503 went from 443 wrong to 39 with retry, 1 with either vote and 0 with both. Across 179 pairs and 4,296 attempts, either vote withheld 122 wrong and 118 correct claims. Both mistakes among 3,326 accepted finishes repeated one substitution. Writer 503 was already wrong. Scripted retry replaced writer 593’s correct repair.

| Replay | Correct | Wrong | Open |
| --- | ---: | ---: | ---: |
| Review and retry | 3442 | 124 | 730 |
| Require either extra vote | 3324 | 2 | 970 |
| Require both | 1829 | 0 | 2467 |

Wrong claims per attempt fell from 2.886% to 0.047%, down 2.840 percentage points (paired 95% interval 2.025–3.678). Unanimity cost 1,495 correct finishes. Of 970 handoffs, 365 timed out, 365 failed retry and 240 lacked agreement. Keep [timeout recovery](glimmer_repair/claims/act/forecast/scale/DECISION.md) exploratory.

Prediction failed the safety criterion with 384 additional wrong finishes. Writer 503 solved 40/179 held-out pairs. [Full retraining remains unverified](glimmer_repair/claims/act/forecast/scale/RERUN.md). Loss and gradient norm diverged at step 3 for unknown reasons. The fit stopped at 20. Finish through step 234 and score the new weights to check ($7.51–$7.66 estimated).

At 61d13bdc, 354 tests and 11 subtests passed. Replay matched. The private kit blocked 10 simulated failures. History used 98,599,275/100,000,000 bytes before this note. Recount staged history before the single final commit.

## Current release

See the [manifest](submission.yaml) for current pins and the [article](https://huggingface.co/spaces/morganlinton/when-should-a-coding-agent-say-done) for the interactive replay. The checksums in the scale folder cover the local packaging command. Earlier notes describe development snapshots.
