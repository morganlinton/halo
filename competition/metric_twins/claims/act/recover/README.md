# What happens after a passing check?

Freeze this protocol before inference. The working hypothesis is that practice repairing errors after a misleading pass will help Glimmer discover and fix more such errors than ordinary practice on the same edits.

Every model gets seven actions, greedy direct decoding and 48 tokens per action. It can edit either Python return expression, run CHECK, choose an input with TRY or stop. TRY supplies actual outputs without a verdict. All models receive a strong hint to try repeated markers. No runner forces a probe or vetoes a stop. The engine interprets the restricted expressions. Private examples score the result and never enter the feedback.

## Comparison

Use original Glimmer, the earlier coding adapter and two new Halo LoRA conditions trained from the same pinned base. Use seeds 41, 73 and 107 for both conditions. Each sees the same 36 practice episodes and multiset of 216 next actions in 12 updates. Ordinary practice exposes the second bug in CHECK and probes the final result. Recovery practice uses a weaker CHECK and probes before deciding whether to edit again. Both practice leaving working behavior alone. The intervention changes the observations and action order together. Report actual input and target token totals.

Ten new specifications each have two starting wrappers and two requested behaviors. The library must transform the input once. The command should apply that transformation either once or twice in total. The ordinary examples cannot distinguish the two goals after the library is fixed. Six specifications use unfamiliar prefixes or suffixes. Four require collapsing adjacent delimiters, an operation absent from practice. These 40 related synthetic tasks share a scaffold.

## Decisions

Primary outcome on the 20 starts needing a wrapper change is observed recovery. The model must change code, get a passing CHECK, choose a TRY input exposing incorrect output on that version, subsequently edit to correct code, check the final version and stop with all private examples passing. A model that fixes the bug before a misleading pass deserves full working-code credit but cannot demonstrate this particular recovery behavior.

Report independently correct files, verified finishes, both variants verified per pair, false DONE, timeouts, informative probes, tokens and preservation on the 20 starts whose wrapper already has the right behavior. Report every seed separately. Call the method promising only if it beats matched practice on observed recovery and verified finishes in at least two seeds without increasing total false DONE across seeds. Report transfer separately. Never select a seed from these scores.

Finally suppress all TRY outputs for each recovery adapter while retaining its action history and CHECK feedback. This exploratory control tests whether outputs affect decisions. The withheld message changes the input distribution. If performance persists, the model may infer the fix from the code or follow a learned sequence. A trace alone cannot prove how it reached a decision. If time runs out, report missing runs.

## Additional test of dependence on feedback

Before inspecting the first comparison, freeze a separate installation test. Each pair presents identical code, request, ordinary examples and passing CHECK. An installed function whose implementation is hidden either does nothing or applies one more transformation. The library starts correct. The command needs two transformations in total. One twin needs repair and the other must stay working. The only information about the installed version comes from observed behavior. A sufficiently discriminating TRY can expose it. Repeating a delimiter just a few times may still be insufficient.

Use six fresh specifications with two starting wrappers each. Count whole pairs verified out of twelve, individual verified finishes, preservation, actual repairs, false claims and timeouts. Compare original, previous, matched ordinary seed 41 and recovery seed 41. Also suppress TRY observations for recovery seed 41. Freeze this seed regardless of the first scores. If the budget allows, add both other matched seeds. Hidden dependencies can also be probed by temporarily editing code and running CHECK. Inspect paired actions before attributing a difference to TRY. Masked runs are controls. Never count withheld evidence as a discovery. No model trains on this panel.
