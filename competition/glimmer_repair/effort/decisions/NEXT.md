# Can an AI analyst change its recommendation for the right reason?

An engineering lead has two ways to run a coding agent. Each passes four of eight runs. One covers every ticket once. The other solves half the tickets twice. Which should the lead deploy? For broad coverage choose the first. For repeatable success choose the second. A useful analyst should also recognize when the logs cannot answer the question.

## What changed our minds on December 3

The [first quiz](../held_out/README.md) showed a real gain on its own questions. Its simulator stopped after success, so a shortcut could count passes and get the right number of solved tickets. The [harder test](results/README.md) allowed repeated successes. All training methods tied on average. Pairing alone has yet to earn a general claim.

Across three twin runs, only 16 of 36 question comparisons passed under both layouts. Another 13 passed only with a row per ticket, and two only with a row per execution. These are repeated measurements of twelve questions. We can test whether explicitly teaching the model to group executions by ticket helps.

## December 4 · Teach the missing operation

Build a generator that takes a candidate shortcut and searches small synthetic histories for two witnesses. On one history the shortcut agrees with the reference. On the other it changes the recommendation incorrectly. Preserve total successes where possible. Validate the intended decision independently in Python and SQL. Keep ties and zero denominators.

Use those witnesses to select practice cases. Teach the grouping step through executable SQL. For example, first produce one row per ticket with a count of passes, then average the indicator for at least one pass or for every run passing. Give the model only a schema and a question at inference. Training examples must expose the distinction through the question and target SQL. Changing hidden test rows alone cannot teach it anything.

Add a third case where the log contains only totals and no stable ticket identifier. Two histories can now give exactly the same visible data and opposite answers. The analyst should ask for the missing linkage. Include answerable controls so always asking fails. Keep this extension separate from the SQL score.

## December 5 · Try to disprove the idea

Freeze new tasks, family splits, judging code, checkpoints, prompts and costs before inference. Retire both previous quizzes for development. Hold out entire workflows such as flaky CI reruns and deployment rollbacks. Include uneven retry counts, unrelated identifiers, ties and naturally worded questions written independently. Keep all variants of each underlying decision together. Avoid hints from column names or output ordering.

Compare original Glimmer, a strong prompt that explicitly asks it to identify the unit, and Halo adapters. First isolate the teaching step by training ordinary and grouped SQL on identical questions with matched budgets. Then, if affordable, isolate witness selection by comparing random and witness-selected practice with the same SQL style. Keep the inference prompt identical across the main arms. Report the prompt intervention separately. With limited credits, prioritize a paired pilot and label it exploratory. Multiple seeds and a fresh confirmation are needed for a stronger claim.

Award one decision point only if the analyst gets both goals right, changes its recommendation when the evidence flips, and keeps it when only the layout or wording changes. Require correct numerical results too. Report ties, wrong recommendations from runnable SQL, invalid answers, unnecessary questions and justified requests separately. Report each seed and uncertainty grouped by independent workflow family. If there are too few families, show raw counts. Recheck general reasoning and older skills.

## December 6 · Decide what the evidence supports

Advance the method only if it improves over ordinary training and the strong prompt across fresh families and seeds without a material regression. Define the regression tolerance before running. Otherwise publish no superiority claim. Keep the original result in its original scope. A useful deliverable either way is a reusable test that exposes an attractive wrong recommendation and shows exactly which records prove it wrong.

December 6 is an internal review. Keep the entry private. If including this study, refresh the release inventory, reproduce from clean inputs, include the control and probe generators, archive the relevant adapters and predictions, and recheck publication links and competition rules before seeking approval.
