# Could a cheap check tell us when to spend more tokens?

We designed this replay after observing aggregate scores on the 32 changed requests. It is exploratory. Keep all earlier comparisons. Use the same 1,024-token direct answers from original Glimmer or the selected adapter as the first attempt. Use the saved 8,192-token free response from original Glimmer as the fallback. It receives the same question independently. It never sees the first answer or any feedback.

Make the routing decision using only two previously fixed ten-row logs. Report both sources under all of these rules.

* Never retry.
* Retry if either tiny execution fails.
* Also retry for an invalid result shape on either log. Require one three-column numeric or missing answer per setting.
* Also retry if the result violates any of the seven [changes](../../log_sweep/six/fresh/INVARIANTS.md). This requires knowing the unit and which changes should matter.
* Retry on a mismatch with the exact reference on the original tiny log, the alternative alone or either. Count these separately. They require a trusted numerical example.

On a retry use the fallback even if it fails. Report correct, runnable wrong, unusable, complete pairs, gains and losses from the first answer. Count all generated tokens from both attempts. Compare with calling the longer original model alone, and with retrying a uniformly random subset of the same size in expectation. Report the expected number correct and expected tokens under random routing. Longer replies can correlate with harder requests.

Call a routing rule promising on this panel only if it saves generated tokens versus the long model alone, matches or improves both its correct and complete counts, introduces no additional runnable errors and beats random routing on expected correct answers. Show every rule, including failures. Token counts exclude input, test execution, loading and serving overhead. They cannot establish latency, energy or dollar savings. The scoring histories are used only after routing. These same cases informed the earlier choice of output wording.
