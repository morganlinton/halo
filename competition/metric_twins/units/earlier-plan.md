# Metric Twins competition plan

## Proposed direction

The [coding agent effort prototype](../effort/README.md) moves the same measurement problem to software engineering. Its calculator works locally. No model has been trained on these examples. The earlier project below remains available as a fallback while the direction is decided.

## Earlier experiment

**Can Halo teach Glimmer to return the right sales number when the question or database changes?** A query can run perfectly and still give a business the wrong answer. Show how often training prevents that mistake, how often it introduces one, and whether pairing adds anything beyond ordinary training.

## Schedule

| Target in California | Work | Evidence needed to move on |
|---|---|---|
| Dec 3 | Compare ordinary training, question twins and price representation twins. Rebuild the existing candidate from scratch. | All three training seeds, identical examples, raw predictions, replayable scores and a record of any failures |
| Dec 4 | Challenge the incumbent and any qualifying challenger on the independent validation set. Check general reasoning and inspect regressions. | Results by layout and scenario, including invalid queries and runnable wrong answers |
| Dec 5 | Freeze the model, prompt, decoding, evaluation and comparison before the final quiz. Run the locked comparison once. | Model and dataset hashes, complete results, a clean reproduction command and a release rehearsal |
| Dec 6 | Review the public package and aim to submit with Morgan's approval. | Working anonymous links, correct fork and App, verified manifest and a public writeup |
| Dec 7–10 | Allow time for packaging or access problems. | Confirm the submitted revision and leave time for the App to record it before Dec 10 at 2:59 pm Pacific |

## How we decide

- The [three-way experiment](README.md) fixes selection before scoring. The existing [candidate](../release/README.md) stays available until another checkpoint earns its place. Report every seed. Never choose a checkpoint by its final quiz score.
- Independent validation uses 24 scenarios, four new wording pairs per scenario and four fixture databases. Compare original Glimmer, the incumbent and its ordinary control. Add the selected challenger and its matched ordinary control if it qualifies. Advance a replacement only if it improves pair accuracy over both original and incumbent, lowers runnable wrong answers versus original, and preserves single accuracy. Check the general reasoning sample before switching.
- Treat the scenario as the independent unit. Report differences by scenario, alongside totals. Separate queries that fail to run from queries that return a wrong answer. Do not claim measured confidence or broad SQL mastery.
- If pairing loses, report that result. A useful outcome could be identifying which training examples transfer and releasing a reproducible way to catch silent SQL errors. If a gain disappears on fresh data, narrow the claim and show the regression.
- The final 128-question quiz stays separate from validation. Freeze the comparison first. Report the outcome even if it reverses the development ranking.

## What judges should be able to do

1. Open the demo, change one phrase and see which receipt lines count. Switch stores to see a plausible wrong query pass once and fail elsewhere.
2. Run one command in the pinned Halo image, inspect the actual SQL, and reproduce the comparison. Provide the source revision needed when running from the original Halo checkout.
3. Find the exact training examples, model revision, adapter, evaluation fixtures, logs and costs. Check the data for overlap, review all credits and citations, and explain what Modal, Hugging Face and Nebius contributed.

## Publication remains a separate decision

The private repository records progress. Before publication, review third-party credits, team membership, licenses, secret scans, file sizes and any optional redacted session material. Confirm the direct public fork and App. Review the model and dataset cards, Space, demo, X draft and destination links. After approval, verify anonymous access and add the real links to the manifest. Read section 7 together before marking the submission for final review. Follow the [participant rules](../../../AGENTS.md) and [competition terms](https://whitecircle.com/halo/competition/terms.md).

## Release checks

Run `git fetch halo competition` and then `python -m competition.metric_twins.release.check /path/to/staged-package` from the checkout. This reads the current template, verifies ancestry and staged checksums, checks referenced files and counts committed history bytes. It lists open fields. It cannot confirm anonymous access, permissions, or that the organizers recorded a push.
