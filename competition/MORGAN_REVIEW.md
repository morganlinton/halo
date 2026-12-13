# Morgan’s release checklist

**Candidate 1. Deadline December 13, 2026, 11:59 PM Pacific.** Aim for December 12. Reserve Sunday for fixes.

## Results log · December 6

[Brief](SUBMISSION.md) · [Article](space/index.html) · [X draft](X_DRAFT.md) · [Results](metric_twins/claims/act/forecast/COVERAGE.md)

Writer 503 went from 443 wrong to 39 with retry, 1 with either vote and 0 with both. Across 179 pairs and 4,296 attempts, either vote withheld 122 wrong and 118 correct claims. Both mistakes among 3,326 accepted finishes repeated one substitution. Writer 503 was already wrong. Scripted retry replaced writer 593’s correct repair.

| Replay | Correct | Wrong | Open |
| --- | ---: | ---: | ---: |
| Review and retry | 3442 | 124 | 730 |
| Require either extra vote | 3324 | 2 | 970 |
| Require both | 1829 | 0 | 2467 |

Wrong claims per attempt fell from 2.886% to 0.047%, down 2.840 percentage points (paired 95% interval 2.025–3.678). Unanimity cost 1,495 correct finishes. Of 970 handoffs, 365 timed out, 365 failed retry and 240 lacked agreement. Keep [timeout recovery](metric_twins/claims/act/forecast/scale/DECISION.md) exploratory.

Prediction failed the safety criterion with 384 additional wrong finishes. Writer 503 solved 40/179 held-out pairs. [Full retraining remains unverified](metric_twins/claims/act/forecast/scale/RERUN.md). Loss and gradient norm diverged at step 3 for unknown reasons. The fit stopped at 20. Finish through step 234 and score the new weights to check ($7.51–$7.66 estimated).

At 61d13bdc, 354 tests and 11 subtests passed. Replay matched. The private kit blocked 10 simulated failures. History used 98,599,275/100,000,000 bytes before this note. Recount staged history before the single final commit.

## Verify all 15 publication files

Set HUB_DIR to the package root. Earlier counts exclude the Space. Run here and on anonymous copies pinned to all four revisions. Reject extra payloads.

```sh
set -e
s="$PWD/competition/metric_twins/claims/act/forecast/scale/HUB_SHA256SUMS"
(cd "${HUB_DIR:?}" && shasum -a 256 -c "$s")
shasum -a 256 -c - <<'SPACE'
ce5fb28c8adb1728169d3208095c698e510a90cfc7be691f309bdd0385351db9  competition/space/README.md
61dfdef8bbecc4b2037021b2de5da9680b75fe41b26dcff23023ee3443c34a0c  competition/space/index.html
SPACE
```

Confirm rights, team, App, sessions and partner evidence. After approval publish Apache-2.0 packages under morganlinton (metric-twins-glimmer-30b-503, metric-twins-repair-train, metric-twins-repair-eval). Push approved code to the direct fork’s work branch. Publish Space metric-twins. Check signed out before posting on X. Fill URLs, pins and disclosures. Read section 7. Require separate approval for final review. Push identical private and public commits.
