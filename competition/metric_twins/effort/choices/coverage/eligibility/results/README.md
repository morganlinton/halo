# Glimmer often ranks the right evidence higher but still accepts the wrong record

The existing SQL candidate remains selected. None of the nine Halo adapters or original Glimmer solved a full pair on exact evidence selection. Each pair requires 16 correct binary choices. The [full tables](tables.md) show why an exact score of zero hides large differences. Original Glimmer got 387 of 512 individual choices right. Matched training got 391, 226 and 356. The middle run accepted 510 fields, including 286 irrelevant ones.

On the easier question of whether the records cover every ID, original Glimmer solved 12 of 32 pairs. Ordinary training solved 8, 8 and 12. Matched training solved 11, 8 and 9. Shuffled training solved 9, 6 and 13. No training method improved the average. Ordinary training used more input tokens because each turn repeats the instructions. Matched and shuffled training had equal token counts. All arms saw the same answers.

## Show the mistake

Open pair 13 in the replay. Eight suggestions have display records. Only seven have insertion records. Original Glimmer includes display confirmation when asked about insertion, so the calculator reports complete coverage. Suggestion 894 has no insertion verdict. The exact insertion rate remains unknown. The same mistake survives the alternate wording.

## What to test next

In an exploratory check, original Glimmer gave the eligible goal a higher Y minus N score in 142 of 160 comparisons where the correct answer changed. Yet it accepted the right goal and rejected the other in only 71. The ranking check tells the scorer that exactly one goal qualifies. A deployed system lacks that information. Neither number measures calibrated confidence.

Test whether Glimmer can state which event each field measures before deciding whether it counts. Include fields that cover both goals or neither. Use a separate development set to compare a fixed threshold with a calibrated one. Freeze that choice before testing on new workflows. Keep the current quiz for diagnosis. Require lower false completeness and better exact selection across seeds.

## Scope and audit

Eight synthetic workflows contribute four correlated pairs each. The generator defines what counts as a verdict. For example it treats a passing reproducer as the operational measure of a bug fix. Real teams may require stronger evidence. The model sees one description at a time. Code handles IDs. Different interfaces and different quizzes prevent a direct comparison to the earlier coverage scores.

The [first job](stopped/job.json) trained the first ordinary adapter, then the evaluator misread the adapter flag and stopped before scoring it. We fixed argument parsing and repeated the complete comparison in [one job](job.json). The original predictions match byte for byte. The two first-seed adapter files have different hashes. We report only the scored adapter from the complete job. The stopped job's metadata stays alongside it.

The [protocol](../README.md) predates inference. The individual and ranking checks followed the early results. [Scores](scores.json) and all raw Y and N scores are available here. The archive stores weight digests and training records. The weights remain private.
