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

## Results

Only the selected adapter followed by the alternative exact check met the rule. Checking both logs made identical choices. The alternative sent 19 of 32 requests to the long model. The combination got 30 right with no runnable errors, two unusable answers and seven complete pairs. It generated 101,988 tokens including retries. Always using the long original generated 161,302 tokens, got 29 right and solved six pairs. The same exact check after a short original answer got 28 right. Without trusted numbers none of the routing rules met the criterion. The successful comparison saves about 37% of generated tokens on this reused panel. The [prospective repeat](confirm/README.md) fixes that rule before new predictions.

| First | Retry rule | Retries | Correct | Wrong | Unusable | Pairs | Gained | Lost | Tokens | Random correct | Random tokens | Meets rule |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| base | never | 0 | 13 | 9 | 10 | 0 | 0 | 0 | 6773 | 13.0 | 6773.0 | False |
| base | execution | 9 | 22 | 9 | 1 | 3 | 9 | 0 | 48998 | 17.5 | 52139.1875 | False |
| base | shape | 10 | 23 | 8 | 1 | 3 | 10 | 0 | 55434 | 18.0 | 57179.875 | False |
| base | invariants | 10 | 23 | 8 | 1 | 3 | 10 | 0 | 55434 | 18.0 | 57179.875 | False |
| base | original | 13 | 26 | 5 | 1 | 5 | 13 | 0 | 73913 | 19.5 | 72301.9375 | False |
| base | alternative | 18 | 28 | 0 | 4 | 5 | 15 | 0 | 109726 | 22.0 | 97505.375 | False |
| base | either | 18 | 28 | 0 | 4 | 5 | 15 | 0 | 109726 | 22.0 | 97505.375 | False |
| selected | never | 0 | 13 | 10 | 9 | 2 | 0 | 0 | 2134 | 13.0 | 2134.0 | False |
| selected | execution | 9 | 21 | 10 | 1 | 3 | 8 | 0 | 40857 | 17.5 | 47500.1875 | False |
| selected | shape | 10 | 21 | 9 | 2 | 3 | 8 | 0 | 49049 | 18.0 | 52540.875 | False |
| selected | invariants | 10 | 21 | 9 | 2 | 3 | 8 | 0 | 49049 | 18.0 | 52540.875 | False |
| selected | original | 16 | 27 | 3 | 2 | 6 | 14 | 0 | 83968 | 21.0 | 82785.0 | False |
| selected | alternative | 19 | 30 | 0 | 2 | 7 | 17 | 0 | 101988 | 22.5 | 97907.0625 | True |
| selected | either | 19 | 30 | 0 | 2 | 7 | 17 | 0 | 101988 | 22.5 | 97907.0625 | True |

Replay with the following command.

```bash
python -m competition.glimmer_repair.effort.audit.prompt_check.channel.route competition/glimmer_repair/effort/audit/prompt_check/channel
```
