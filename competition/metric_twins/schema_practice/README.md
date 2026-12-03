# Does changing the database layout help Glimmer read unfamiliar tables?

For each of seeds 41, 42 and 43, compare four Halo adapters on the same 64 development questions. Each gets 384 answers. Ordinary training sees each answer independently. Twin training sees both meanings in one conversation. Evaluation always asks one question at a time.

Both training sets use the same 12 schemas equally often. Fixed repeats one layout four times per shopping scenario. Rotate shows the same scenario once in each of four layouts. This also changes the number of distinct examples. Comparisons with the earlier wording pilot are descriptive because the SQL targets and scenarios changed too.

The primary score is correct pairs out of 32, averaged across seeds. Report each seed, both layout conditions, original Glimmer, runnable SQL, item and whole scores, and cases correct under every wording. Compare paired minus ordinary within each condition and rotate minus fixed within each training method. The eight underlying cases share two layouts, so the 32 pairs are dependent. Treat gains as exploratory. Do not promote a model on one seed or use the sealed final quiz for selection.
