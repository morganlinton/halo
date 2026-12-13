# When should a coding agent say “done”?

Morgan Linton is the team lead. The entry is in Meta post-training (`ft-meta`). The release candidate is the reviewed-wording twin adapter from seed 41, the first scheduled training repeat. This decision was made after seeing the results. All three repeats and the regular-training controls stay in the entry.

| Milestone | Evidence of completion |
|---|---|
| Freeze the claim and release candidate | Third quiz and training data match the frozen hashes. Both checkpoint files match the seed-41 artifact. |
| Rehearse judging | A clean checkout reloads the candidate, scores both models on all SQL fixtures, and runs a separately scored general reasoning sample. |
| Assemble private release | Model card, full training and evaluation data, static writeup, SQL demo and manifest agree with the score files. Open each artifact before public release. |
| Target submission date (December 6) | Morgan approves the public destinations and wording. Publish the model, dataset and Space, then verify anonymous access. Install the competition App on the direct public Halo fork. Add the actual links and approved X post to the manifest. Review section 7 with Morgan before setting final review and pushing the final branch. |

The [release rehearsal](rehearsal/results.json) reloaded the exact checkpoint on a fresh H200. All 96 SQL predictions reproduced. Both models scored 32/32 on the general check. The [scope audit](scope-audit.json) records exact item-twin matches and paired gains and losses. To regenerate it on CPU, run `python3 -m competition.glimmer_repair.release.scope_audit /tmp/glimmer-repair-run/frozen/quiz`.

The packaged-model evaluation has run from a clean checkout. The new train-from-scratch wrapper combines the already executed frozen data, training and evaluation commands. A fresh end-to-end invocation of that wrapper is still unverified. On a clean, unmodified upstream base, we supplied the entry source from a separate directory through `PYTHONPATH`. The original frozen quiz and four training exports reproduced offline with the pinned tokenizer, and the base working tree stayed clean. The upstream base commit itself lacks the entry’s reproduce script. Before final review, make the pinned entry code and adapter available to a base checkout, set the manifest evaluation command to the public adapter, and test both clean-start paths without credentials.

The official cutoff is December 10 at 22:59 UTC. The public fork and public model, dataset, writeup, and X post are outstanding until their links work without signing in. Run the final limits and history checks after inserting those links. Morgan also reviews the redacted coding-session excerpt before any trajectory is shared. Keep the existing private repository private. The competition setup script is the supported way to create the public fork.

## Does Glimmer struggle with this?

| Original Glimmer, correct out of 24 | Item only | Whole purchase |
|---|---:|---:|
| [First spending quiz](../muse/results/base-score.json) | 21 | 15 |
| [Second quiz](../spending_v2/results/base-score.json) | 21 | 2 |
| [Third quiz](../wording_pilot/results/base-score.json) | 23 | 6 |

Each quiz used different questions and table layouts with the same base model. On the first quiz, Glimmer got 11 of 12 whole-purchase questions right on one layout and 4 of 12 on the other. On the second, it missed all 12 questions that combined web and shop sales. Nine of those queries failed to run. On the third, it got all six questions phrased as “cross out every sale where nobody bought” the product right and missed all 18 phrased the other three ways. The quizzes changed both wording and layout, so the scores alone cannot tell us how much each contributed.

The scope gap appeared on every quiz. On the third quiz, 17 of 18 wrong whole-purchase queries matched the item-only answer on all four fixtures. With the reviewed wording, whole-purchase accuracy rose from 6 to 8, 16 and 17 under paired training and to 9, 20 and 15 under regular training. The shipped candidate fixed three whole-purchase questions and lost one. All three fixes concerned whistles on one layout. The larger gains at seeds 42 and 43 spanned both layouts. These are repeated training runs on the same quiz.

On [identical receipts with four phrasings](../wording_control/README.md), original Glimmer solved 7 of 32 whole-purchase questions. Regular training solved 20, 21 and 22 at seeds 41–43. Twins solved 9, 14 and 22. All seven models missed the bottom-line wording on every case.

The [Modal pilot](../paraphrases/README.md) tested whether giving each training case four phrasings helped. At seed 41 the repeated-wording twin solved 13 of 32 development pairs and the varied-wording twin solved one. Both regular controls scored zero. All four adapters struggled with table and column selection. We kept the earlier release candidate and reserved the new final quiz.

## Rebuild and score

From the root of a clean checkout in the pinned Halo Hopper image on one H200, train the candidate and score base plus adapter with one command. The script creates and prints a temporary output directory by default. Pass a new path to choose the output location.

```bash
bash competition/glimmer_repair/release/reproduce.sh /tmp/glimmer-repair-run
```

For a downloaded adapter, use the following command. The optional ARC-Easy check uses 32 validation records, the first 32 sorted by SHA-256 of record ID from revision `210d026faf9955653af8916fad021475a3f00453` of AllenAI's dataset. Both models get identical messages. An answer earns a point only when its trimmed text equals the choice label. This is a small regression probe.

```bash
python3 -m competition.glimmer_repair.release.evaluate /tmp/glimmer-repair-eval --adapter /path/to/adapter --with-arc
```

For a new quiz, append `--fresh-seed 104` to the evaluation command and choose a new output path. Each integer generates 24 pairs with new receipt contents, dates and products using the same two layouts and four question patterns. The generator checks every reference against the source records. The evaluator records the seed and quiz hashes in `cohort.json`. Use `--seed` separately to control the inference seed for both models. The published scores in this packet refer to the frozen quiz.

## Stage files for publication

Place the original Glimmer LICENSE alongside the downloaded checkpoint files. Use the practice and frozen experiment folders produced by the reproduce command, or matching folders from the frozen training run. The staging command verifies the inputs and writes three directories plus a checksum file outside Git.

```bash
python3 -m competition.glimmer_repair.release.stage /tmp/glimmer-repair-run/practice /tmp/glimmer-repair-run/frozen /path/to/seed-41-checkpoint /tmp/glimmer-repair-release
```

For the 90-second demo, open the [Space writeup](space/index.html) and use the October whistle case. First reveal the item total of $228.41. Ask for the bottom-line totals on those same receipts. Base Glimmer again returns $228.41, while the released adapter returns the verified $483.96. Finish with the three-seed regular-training control. The release candidate still misses the March rivet example.

## X draft for Morgan's review

I tested whether Halo could teach Glimmer to tell "sales of rivets" from "sales on receipts containing rivets." Base Glimmer solved 6/24 whole-receipt questions. After paired training it solved 8, 16 and 17. Regular training helped too. [Writeup link]
