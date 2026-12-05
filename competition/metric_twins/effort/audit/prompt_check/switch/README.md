# Does the answer follow the right bill?

A team is choosing which coding agent to try after a failed run. The log lists both backup quotes. Change the price of one backup. Should the answer change? Now change just the name of the chosen backup. The same price edit should have the opposite relevance.

We saw [sensitivity to worked examples](../README.md) before designing this study. We freeze these new cases and the comparisons below before inference. No training, model selection or prompt search uses the results.

## Design

Eight billing rules each have six synthetic cases. For each case ask about each backup independently. Show the original bills, a change to the first backup only and a change to the second only. All relevant edits must change the true answer. All irrelevant edits must preserve it. Neither worked example contains the answer or a bill from the task. Every prompt is a separate conversation. New wording and rules share operations with practice. This is a controlled test of relevance on arithmetic, with no SQL generation.

Test three direct prompts. The first has no example. The other two contain the same solved example with different numbers. Each prompt gives 288 questions. All ten models get exactly the same text and greedy 256-token cap. For the first two cases per rule, also invite a short calculation before the final number, without an example. Compare on those same 96 questions only. Accept a single integer or, for the calculation condition, a final line containing an integer optionally prefixed by Answer. Invalid replies fail. Report invalid counts and generated text.

## Decisions fixed in advance

* Primary score is complete cases out of 48 without an example. Both routes and all three prices must be right. A training condition helps if it beats original Glimmer in at least two seeds and on average. Pairing must also beat Single and Shuffled by the same rule. Report each rule, each seed and all losses.
* Repeat for each example, and require all 18 answers per case across the three direct prompts for a stricter score. Compare the two worked examples on matched requests. Count valid numerical changes and answers equal in magnitude to that example's bills or total. Also count invalid comparisons. Using an example number can never be correct here.
* Without labels, flag a case if any reply is invalid, a relevant price edit leaves an answer unchanged, an irrelevant edit changes it or switching the backup at fixed prices fails to change it. These tests know which inputs should matter. They do not know the correct numbers. Report how many complete failures they catch, how many incorrect cases still slip through and how many correct cases are flagged. A constant reply fails even when insensitive to the example.
* The calculation comparison is secondary. Report all 16 matched cases and invalid replies. Call a result robust to this instruction only if a condition beats original Glimmer under both formats on this subset by the primary rule. A strict output parser may penalize helpful prose. The eight rules share structure. Repeated edits and training seeds do not create independent user questions.

This design cannot measure general coding ability, human preferences or the frequency of mistakes in production. Prices are illustrative. The original SQL candidate remains fixed.
