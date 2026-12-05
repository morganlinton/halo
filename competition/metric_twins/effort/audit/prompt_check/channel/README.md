# What if Glimmer can choose how to answer?

All earlier SQL comparisons force the start of a user-facing reply. This is an important limit on the base comparison. Here we let Glimmer choose the next recipient using the pinned Halo template and its default high reasoning strength. We also run the forced direct prefix at the same larger cap. Compare original Glimmer and the fixed original SQL adapter in both modes on all 64 explicit prompts. These prompts reuse the new-layout diagnostic after its wording change. No tuning or selection follows from these results.

Use seed 41, greedy batches of four and a total cap of 1,024 generated tokens per request, including any private calculation. Keep only the final user reply, token count, whether an internal turn occurred, whether the sequence hit the cap and whether a user reply was found. Missing replies fail. Grade any visible answer at the cap with the usual SQL scorer. Keep original 256-token results separate. A different batch generation length can affect numerical decoding.

Primary comparison is complete pairs with free recipient choice on the changed meanings. Require more pairs, fewer runnable errors and no increase in unusable outputs to claim transfer. Report both halves, both modes, singles, token costs, truncation and failures, including any reversal of the direct comparison. This is one adapter on reused data. It cannot establish a general advantage over a reasoning model.

## Extension fixed after observing truncation

Original Glimmer used all 1,024 tokens on every free run without producing a user message. The selected adapter answered directly every time. Thus the short cap mostly measures whether an answer arrives. To examine this limitation, repeat free generation with an 8,192-token cap for both models on the entire 32-request changed half. Keep the same comparison rule. Report this extension separately. Do not replace the short results. Do not infer the accuracy of unfinished answers. No further increases are planned.

The first local replay encountered a worker exception on an empty answer. SQLite treats an empty or comment-only statement as having no result description. The worker now returns invalid SQL in that case. A regression test covers both inputs and the original empty result set check remains. No model prediction changed.
