# Metric Twins

**Teaching AI to measure AI**

Can an AI analyst measure coding-agent workflows accurately? An engineer deciding whether to allow retries needs to know how often an agent passes on its first attempt and how often it eventually passes. Both numbers can look plausible even when an analyst swaps them.

We use Halo to post-train Muse Glimmer 30B for the Meta track. Glimmer sees a question and a database schema. It writes SQL. SQLite runs that query on four versions of a synthetic agent log. A pair earns one point only if both queries return the right numbers on every version.

## What the evidence supports

On the [development comparison](effort/results/README.md), original Glimmer solved 4 of 16 pairs. Ordinary training solved 14, 14 and 12. Paired training solved 14, 16 and 8. Requiring both phrasings gave 36 of 48 opportunities for ordinary training and 34 for twins. These are repeated observations on the same questions.

In the weakest twin run, twelve wrong queries counted a shared outcome code where the analyst needed an issue ID. Changing the counted column fixed those twelve queries in a diagnostic replay. The next experiment asks whether Glimmer can learn that distinction on new logs.

The [identifier experiment](effort/key_results/README.md) is complete. The earlier ordinary recipe leads. Keep seed 41 as planned. Before the final quiz, decide whether the evaluation supplies a field dictionary, define that dictionary consistently for all models and freeze the comparison. Verify that the package uses the actual selected weights.

## Dec 3 · Build a fair challenge

- Construct practice examples where multiple issues share one outcome, one issue has several attempts and issue numbers repeat across projects. Vary which column identifies the issue. Sometimes the join key really is the right thing to count.
- Include a simple log where the wrong count happens to match. Change only the grouping in another log so the mistake becomes visible. Check every answer with independent Python arithmetic.
- Keep development names, wording, schema families and final examples out of training. Add a separate development check with plain field definitions for every model. This measures how much a better schema description alone helps.
- Freeze the new comparison before inference. Match examples, supervised answers, token budgets, decoding and seeds across ordinary and paired training. Include original Glimmer and retain the earlier runs as historical controls.

## Dec 4 · Decide what survives

Report every seed, runnable wrong answers, pair accuracy and pairs correct under both phrasings. Break out shared-key mistakes and losses on previously correct tasks. Separate gains from changing the data, changing the prompt and pairing. If the budget supports only a pilot, label it exploratory.

Choose the recipe by mean development accuracy across both phrasings, then worst seed, then the simpler recipe. Use the first scheduled seed for the candidate. Record the choice, hashes, comparisons and scoring rules before opening the reserved quiz.

## Dec 5 · Verify the claim

Run the frozen comparison on the reserved schemas once. Report every outcome. Keep later changes separate from that result. Check general reasoning against the original model. Rehearse a clean reproduction, reload the saved adapter and verify the manifest against the current organizer template. Record failures and unmeasured requirements.

## Dec 6 · Prepare the contest handoff

Build a 90-second walkthrough. Start with six issues passing tests and five receiving approval. Show how a query that counts shared codes reports two and one. Reveal the rows, compare the trained answers and show a remaining failure. Include all seeds in the interactive demo.

Prepare model and dataset cards, a factual outline for Morgan's writeup, platform usage, attribution and a release checklist. Keep the package private. Morgan decides when to publish and submit.

The [earlier experiments](units/earlier-plan.md) explain where the method came from. Their scores and release package apply only to those experiments. The submission draft tracks the coding experiment. The earlier manifest and description remain available in revision `982560ff`.
