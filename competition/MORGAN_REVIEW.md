# Morgan’s release checklist

**Private candidate 1. Deadline December 13, 2026, 11:59 PM Pacific.** Aim for December 12. Reserve Sunday for fixes.

## Approve the evidence

[Brief](SUBMISSION.md) · [Article](space/index.html) · [X draft](X_DRAFT.md) · [Results](metric_twins/claims/act/forecast/COVERAGE.md)

Writer 503 went from 443 wrong to 39 with retry, 1 with either vote and 0 with both. Across 179 pairs and 4,296 attempts, either vote withheld 122 wrong and 118 correct claims. Both mistakes among 3,326 accepted finishes repeated one substitution. Writer 503 was already wrong. Scripted retry replaced writer 593’s correct repair.

| Replay | Correct | Wrong | Open |
| --- | ---: | ---: | ---: |
| Review and retry | 3442 | 124 | 730 |
| Require either extra vote | 3324 | 2 | 970 |
| Require both | 1829 | 0 | 2467 |

Wrong claims per attempt fell from 2.886% to 0.047%, down 2.840 percentage points (paired 95% interval 2.025–3.678). Unanimity cost 1,495 correct finishes. Of 970 handoffs, 365 timed out, 365 failed retry and 240 lacked agreement. Keep [timeout recovery](metric_twins/claims/act/forecast/scale/DECISION.md) exploratory.

Prediction failed the safety criterion with 384 additional wrong finishes. Writer 503 solved 40/179 held-out pairs. [Full retraining remains unverified](metric_twins/claims/act/forecast/scale/RERUN.md). Loss diverged at step 3. Finish through step 234 and score the new weights to check ($7.51–$7.66 estimated).

## Publish only after approval

1. Confirm team, reuse, licenses, partner video requirements and redacted sessions. Approve public history, article and X copy. Use organizer setup with `--name halo_competition` for the direct fork. Check App access on both repos.
2. Use **Halo Hub review**. The older Glimmer competition folder lacks licenses. Set `HUB_DIR` to the absolute package folder. From the checkout run
   ```sh
   sums="$PWD/competition/metric_twins/claims/act/forecast/scale/HUB_SHA256SUMS"
   (cd "${HUB_DIR:?Set HUB_DIR}" && shasum -a 256 -c "$sums")
   ```
   Require all 13. Publish Apache 2.0 packages under `morganlinton/`. Upload selected to `metric-twins-glimmer-30b-503`, training to `metric-twins-repair-train`, evaluation to `metric-twins-repair-eval`. Pin revisions. Repeat checks on anonymous downloads. Only 503 ships as weights. Check adapter load and splits (4212/48/179).
3. Push approved HEAD to public `morganlinton/halo` branch `work` with review off. Publish competition/space at `morganlinton/metric-twins`. Test signed out. Post the Space on X.
4. Fill Hub, writeup, post and partner links. Finalize brief and branch. Include the handoff breakdown in both brief and quoted manifest extra. Stop on any failed check or name conflict.
5. Read manifest section 7 together. Require separate Morgan approval to enable `final_review`. Reserve one manifest commit. Check schema, replay, secrets and projected history below 100 MB. Push identical private and public commits. Check hashes and links. Allow several App cycles before cutoff.
