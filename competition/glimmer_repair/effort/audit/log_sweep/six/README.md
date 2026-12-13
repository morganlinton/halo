# How many attempts does a SQL smoke test need?

An engineering lead can check a dashboard on six attempts by hand. One issue passes immediately. One needs a retry. One never passes. Review rejects both successful patches. The seven different quantities in the original quiz now have seven different answers. The quiz asks eight questions because “passed eventually” and “passed regardless of review” count the same thing.

| Quantity | Calculation | Answer |
| --- | --- | ---: |
| Accepted issues | Neither patch was accepted | 0 |
| Immediate passes | First issue | 1 |
| Eventual passes | First and second issues | 2 |
| All spending per solve | (2 + 3 + 5 + 7 + 11 + 13) / 2 | 20.5 |
| Passing spending per solve | (2 + 5) / 2 | 3.5 |
| Passes per attempt | 2 / 6 | 0.3333 |
| Solved fraction of issues | 2 / 3 | 0.6667 |

Four attempts already suffice if all issues eventually pass. Use two immediate passes and one second-try pass, all rejected. With bills of 2, 3, 5 and 7 the answers are 0, 2, 3, 5.6667, 4, 0.75 and 1. Fewer than four attempts cannot give three distinct counts while separating the two rates from each other and the counts. With three attempts the only possible distinct counts include one, which collides with the solved fraction. If at least one issue must fail permanently, six is minimal. Its three attempts leave room for at most two others in a smaller log, too few for three distinct counts. Minimality concerns this single-setting numerical distinction only.

## Diagnostic fixed before scoring these small logs

Replay 48 archived questions under both prompt styles for original Glimmer and nine adapters. This design uses known question meanings and follows inspection of earlier results. It is retrospective. Keep model selection and original grades unchanged.

Compare the four and six rows above with every multiset of issue outcomes using the same number of attempts, weighted equally. Assign the same increasing prime bills in canonical issue order, with permanent failures last. This comparison enumerates outcome patterns only. The histories share bills, identifiers and a single setting. For a ten-row check add a second effort setting with three failures and one immediate accepted success in a different repository to the six rows. This tests undefined cost per success, grouping and repository filters. Apply the same additions to all six-row alternatives.

Count how many originally runnable wrong answers each check catches, how many it misses and how many originally correct answers it challenges. Count new execution failures separately. Report the simple original fixture for context. Split by model, prompt style and topic. Count repeated predictions as repeated user requests. No inference, fitting or checkpoint selection uses these histories. Tiny fixtures cannot establish general SQL correctness.

## What the checks caught

We froze the design at bad2bcfa. Of 960 archived answers, six did not run on the original quiz. Of the remaining 954, the original four fixtures exposed 153 wrong answers. Each row below describes one small log design instantiated for the appropriate repository and layout.

| Log | Known errors caught /153 | Mean over same-size patterns | Best pattern in hindsight |
| --- | ---: | ---: | ---: |
| Original simple fixture | 47 | — | — |
| Four | 109 | 92.8 | 129 |
| Six | 142 | 101.27 | 142 |
| Ten | 153 | 144.58 | 153 |

None of these 140 alternatives challenged an original pass or caused a new execution error. Ten exposed all 24 runnable errors from plain original Glimmer and all 12 from the selected adapter. Many alternatives did well too. This is a compact regression test for specific known mistakes. It has no measured detection rate for new mistakes. The six-row and ten-row results also depend on which mistakes recur across models.

In [the report](report.json), checks start with the simple fixture followed by the cases in order. A dot means match, x means mismatch and e means execution error. Excluded answers have an empty string. Rebuild the report or open the generated offline demonstration and download the SQLite files directly from it.

```bash
m=competition.glimmer_repair.effort.audit.log_sweep.six
python -m "$m.score" >/tmp/small-logs.json
python -m "$m.demo" /tmp/small-logs.html
```
