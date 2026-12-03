# Metric Twins

**Teaching AI to measure AI**

Can an AI analyst measure coding-agent workflows accurately? An engineer deciding whether to allow retries needs to know how often an agent passes on its first attempt and how often it eventually passes. Both numbers can look plausible even when an analyst swaps them.

We use Halo to post-train Muse Glimmer 30B for the Meta track. Glimmer sees a question and a database schema. It writes SQL. SQLite runs that query on four versions of a synthetic agent log. A pair earns one point only if both queries return the right numbers on every version.

## Contest plan

1. Compare original Glimmer with ordinary and paired training on the [coding workflow quiz](effort/README.md). Report all three training seeds, including regressions.
2. Inspect runnable wrong answers by metric and database layout. Check whether the same error survives a change in wording. Keep the final quiz separate.
3. Freeze the recipe and evaluate on fresh schemas. Check general reasoning and rehearse from a clean checkout. Report ordinary training if pairing adds no reliable benefit.
4. Aim for a Dec 6 review. Publication and submission need Morgan's approval.

The [earlier experiments](units/earlier-plan.md) explain where the method came from. Their scores and release package apply only to those experiments. The submission draft tracks the coding experiment. The earlier manifest and description remain available in revision `982560ff`.
