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

## Results

On fresh backup choices, all nine Halo adapters beat original Glimmer on complete cases without an example. Original solved zero of 48. Single solved 13, 18 and 11. Twin solved 12, 11 and 13. Shuffled solved 17, 13 and 12. Pairing failed the planned comparison. Across all three direct prompts the trained models still solved between seven and seventeen complete cases each. Most cases remained unsolved.

Changing only the example numbers changed 158 original numerical replies, with another 16 comparisons invalid. Every trained run changed fewer replies, but one still changed 128. Stability can hide mistakes. For example, Single 41 passed the relevance checks on 20 cases with a wrong answer.

Letting Glimmer show a calculation narrowed the gap. On the matched subset original went from zero to four complete cases out of sixteen. No training condition met the rule for an advantage under both formats. The direct result applies to short numerical answers. We cannot claim that the trained models generally outperform a model allowed to show its work.

We froze this test at 03c371b7. Changed and invalid comparisons are out of 288. The two rightmost columns use the identical smaller subset. See [replay commands](../README.md) and [all outputs](results/).

| Model | No example /48 | Low /48 | High /48 | All three /48 | Changed number | Invalid comparisons | Direct /16 | Calculation allowed /16 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| base | 0 | 0 | 0 | 0 | 158 | 16 | 0 | 4 |
| single-41 | 13 | 22 | 19 | 13 | 27 | 0 | 4 | 4 |
| twin-41 | 12 | 12 | 12 | 12 | 12 | 11 | 4 | 4 |
| shuffled-41 | 17 | 30 | 32 | 17 | 14 | 0 | 6 | 6 |
| single-42 | 18 | 18 | 19 | 15 | 26 | 1 | 6 | 7 |
| twin-42 | 11 | 21 | 19 | 11 | 21 | 0 | 4 | 4 |
| shuffled-42 | 13 | 15 | 17 | 12 | 32 | 5 | 4 | 4 |
| single-43 | 11 | 15 | 15 | 7 | 128 | 0 | 4 | 4 |
| twin-43 | 13 | 21 | 17 | 10 | 42 | 15 | 4 | 4 |
| shuffled-43 | 12 | 12 | 12 | 7 | 31 | 0 | 5 | 4 |

The next table counts individual answers out of 288 for each direct prompt, and 96 for matched and work. Flags count cases out of 48 and 16 respectively. A missed failure passed every relevance check despite at least one wrong number.

| Model | Prompt | Right | Invalid | Example number | Flagged | False flags | Missed failures |
| --- | --- | --- | --- | --- | --- | --- | --- |
| base | none | 13 | 44 | 0 | 43 | 0 | 5 |
| base | low | 8 | 16 | 24 | 43 | 0 | 5 |
| base | high | 4 | 0 | 86 | 44 | 0 | 4 |
| base | matched | 2 | 14 | 0 | 14 | 0 | 2 |
| base | work | 27 | 4 | 0 | 11 | 0 | 1 |
| single-41 | none | 111 | 0 | 0 | 15 | 0 | 20 |
| single-41 | low | 169 | 0 | 1 | 10 | 0 | 16 |
| single-41 | high | 167 | 0 | 2 | 11 | 0 | 18 |
| single-41 | matched | 38 | 0 | 0 | 6 | 0 | 6 |
| single-41 | work | 33 | 0 | 0 | 8 | 0 | 4 |
| twin-41 | none | 76 | 7 | 0 | 28 | 0 | 8 |
| twin-41 | low | 104 | 10 | 2 | 25 | 0 | 11 |
| twin-41 | high | 104 | 7 | 2 | 25 | 0 | 11 |
| twin-41 | matched | 26 | 3 | 0 | 9 | 0 | 3 |
| twin-41 | work | 25 | 3 | 0 | 8 | 0 | 4 |
| shuffled-41 | none | 139 | 0 | 0 | 22 | 0 | 9 |
| shuffled-41 | low | 222 | 0 | 2 | 6 | 0 | 12 |
| shuffled-41 | high | 226 | 0 | 0 | 8 | 0 | 8 |
| shuffled-41 | matched | 48 | 0 | 0 | 6 | 0 | 4 |
| shuffled-41 | work | 50 | 0 | 0 | 6 | 0 | 4 |
| single-42 | none | 134 | 0 | 0 | 25 | 0 | 5 |
| single-42 | low | 134 | 1 | 1 | 24 | 0 | 6 |
| single-42 | high | 140 | 0 | 3 | 25 | 0 | 4 |
| single-42 | matched | 47 | 0 | 0 | 8 | 0 | 2 |
| single-42 | work | 47 | 0 | 0 | 7 | 0 | 2 |
| twin-42 | none | 100 | 0 | 0 | 31 | 0 | 6 |
| twin-42 | low | 162 | 0 | 0 | 23 | 0 | 4 |
| twin-42 | high | 159 | 0 | 0 | 24 | 0 | 5 |
| twin-42 | matched | 34 | 0 | 0 | 9 | 0 | 3 |
| twin-42 | work | 37 | 0 | 0 | 11 | 0 | 1 |
| shuffled-42 | none | 82 | 0 | 0 | 25 | 0 | 10 |
| shuffled-42 | low | 150 | 5 | 2 | 26 | 0 | 7 |
| shuffled-42 | high | 159 | 1 | 1 | 21 | 0 | 10 |
| shuffled-42 | matched | 26 | 0 | 0 | 8 | 0 | 4 |
| shuffled-42 | work | 29 | 1 | 0 | 9 | 0 | 3 |
| single-43 | none | 115 | 0 | 0 | 28 | 0 | 9 |
| single-43 | low | 119 | 0 | 14 | 26 | 0 | 7 |
| single-43 | high | 128 | 0 | 20 | 26 | 0 | 7 |
| single-43 | matched | 39 | 0 | 0 | 8 | 0 | 4 |
| single-43 | work | 40 | 0 | 0 | 7 | 0 | 5 |
| twin-43 | none | 140 | 2 | 0 | 31 | 0 | 4 |
| twin-43 | low | 172 | 12 | 0 | 22 | 0 | 5 |
| twin-43 | high | 164 | 12 | 0 | 30 | 0 | 1 |
| twin-43 | matched | 51 | 1 | 0 | 10 | 0 | 2 |
| twin-43 | work | 44 | 1 | 0 | 11 | 0 | 1 |
| shuffled-43 | none | 102 | 0 | 0 | 32 | 0 | 4 |
| shuffled-43 | low | 109 | 0 | 0 | 32 | 0 | 4 |
| shuffled-43 | high | 111 | 0 | 0 | 31 | 0 | 5 |
| shuffled-43 | matched | 35 | 0 | 0 | 10 | 0 | 1 |
| shuffled-43 | work | 36 | 0 | 0 | 10 | 0 | 2 |

Complete cases without an example, out of six per rule in design.py order. The report lists every solved case by rule under every prompt.

| Model | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| base | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| single-41 | 6 | 0 | 6 | 0 | 0 | 1 | 0 | 0 |
| twin-41 | 6 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| shuffled-41 | 6 | 0 | 2 | 0 | 4 | 5 | 0 | 0 |
| single-42 | 6 | 3 | 6 | 0 | 0 | 3 | 0 | 0 |
| twin-42 | 6 | 0 | 0 | 0 | 0 | 5 | 0 | 0 |
| shuffled-42 | 6 | 0 | 6 | 0 | 0 | 1 | 0 | 0 |
| single-43 | 6 | 1 | 4 | 0 | 0 | 0 | 0 | 0 |
| twin-43 | 6 | 2 | 4 | 0 | 1 | 0 | 0 | 0 |
| shuffled-43 | 6 | 1 | 4 | 0 | 1 | 0 | 0 | 0 |
