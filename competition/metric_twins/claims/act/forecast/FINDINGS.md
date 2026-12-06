# Predict the behavior, then test the repair

Glimmer struggled when we asked it to write the expected output character by character. We changed the first action. Glimmer could write a short Python transformation, let a restricted interpreter calculate its prediction, then run both tools. It still had to choose the edits, check them and decide when to stop. No answer key or stop veto was available.

On the original five visible conditions, this method verified 720 of 720 attempts across three seeds. Each included a correct first prediction, an observed match on the final code and an explicit all-clear check before stopping. The same 240 installations recur across seeds, and several conditions share requests. The result measures a small string-editing language. In these conditions a correct prediction program is often directly reusable as the patch. See the separate changed-dependency test below before interpreting the headline.

## No worked answers

The table counts verified finishes after checking equivalence to the encoded reference on all strings. Each denominator pools the same quiz across three seeds.

| Condition | Direct edits | Mark mismatches | Predict text | Predict a program |
|---|---:|---:|---:|---:|
| Familiar development quiz /192 | 171 | 180 | 153 | 192 |
| Reversed requirements /96 | 89 | 93 | 82 | 96 |
| Delete a marker /48 | 48 | 48 | 42 | 48 |
| One edge marker /192 | 186 | 185 | 171 | 192 |
| Extra internal marker /192 | 182 | 179 | 136 | 192 |
| Reversed requirements, observations hidden /96 | 32 | 32 | 14 | 37 |

The original hypothesis failed. Predicting a string lost to marking mismatches at every seed. On the familiar quiz it raised false stops from 10 to 33. Of 192 attempts, 124 started with the right prediction. In 11 of those the model saw a final mismatch and still stopped. A retrospective check requiring a passing test and agreement with the prediction would block 18 false stops and 40 verified finishes. It would still accept 15 false stops.

Direct training also made 10 false stops. Marking mismatches reduced timeouts from 11 to 2. Both exceeded the earlier direct score of 131 and comparison score of 117. Practice, seeds, prompt and batching changed, so the historical comparison cannot isolate a cause.

We tried the executable interface after seeing early text prediction failures. Seed 137 succeeded, then we repeated it unchanged at 181 and 223. All three verified every visible case above. On reversed requests all 48 paired attempts also edited exactly the necessary tools in both directions. With observations hidden, all 96 first predictions were still correct, but the model made 59 false stops and solved zero pairs with exactly the necessary edits. Correct intent alone did not tell the agent what was installed.

The program arm changes both supervision and the tool interface. It uses 81,826 formatted training tokens versus 79,202 for direct and compare and 79,842 for text prediction. Each fit used 180 teaching decisions and ten Halo updates. We cannot isolate the effect of training from the interpreter or claim a general coding improvement. These adapters have no general regression evaluation.

## Bugs that survived the tests

An independent [equivalence check](README.md) found 16 final implementations that passed the original fixtures but differed from the reference. Fifteen had earned verified finishes. All fifteen were text-prediction runs. We kept the original scores and added exact counts in the [per-run data](results/summary.json).

For example, removing `LOG/` in one pass turns `LLOG/OG/` into `LOG/`. A second pass erases the new marker. On the internal-marker task at seed 223, installation 10 of ticket 01, the agent added a second removal to an already working tool. The starter tests and even our original private fixtures missed it. Six of the fifteen rejected finishes involve a separate deletion request whose wording leaves repeated passes less explicit. Those six are wrong under our one-pass reference. The scope requests explicitly specify one pass.

We also tested a way to find a useful input without reading the reference. On scope ticket 03, installation 00, seed 137, two agents turn `parser.bak` into `parser`, pass CHECK and declare success. One uses `removesuffix`. The other uses `replace`. Comparing their wrappers suggests `.bak.`. The first leaves it unchanged. The second correctly returns `.`.

Across 192 checked comparison stops on the simple scope quiz, the public input exposed four disagreements with direct training, including two false stops. Eight extra tests exposed one additional disagreement, the false stop above. Four false stops remained unflagged. Extra tests flagged nothing on the other suites. This diagnostic costs another proposal and an extra execution outside the original action budget.

## Research log

| Private Modal job | Source revision | Work on one H200 |
|---|---|---|
| forecast01 | b69cfc82 | Six comparison and text prediction fits, original Glimmer and four conditions |
| scope01 | 948d53c5 | Three direct fits, scope evaluation, executable pilot |
| repeat01 | 9b493ab2 | Two executable replications and scope evaluation for all three program seeds |

The [protocol](README.md) records the pinned Glimmer revision, Halo recipe, commands and decision rule. We specified the follow-up at e89dfc0d before reading primary predictions. The disagreement check followed the primary results and preceded scoring the direct controls. Nebius supplied seven reused GLM practice requests and eight new DeepSeek scope pairs. Local code supplied the teachers and grading rules. The original Glimmer row used the matched prompt. The exploratory program interface needs its own base comparison. The contest reviewer remains unchanged.

## How much did the later decisions contribute?

We replaced all decisions after the program prediction with a fixed rule that copies the plan into every mismatching wrapper. Across the 720 visible attempts, every initial plan was equivalent to the requested behavior. Literal copying verified 717 and abstained on three. In those three the plan included a redundant replacement that exceeded the one-method edit limit. Dropping identity replacements brought the fixed rule to 720. We devised that simplification after inspecting the failures.

This narrows the claim. Glimmer learned to turn these requests into executable behavior. The original tasks provide little evidence that a learned repair policy adds value once the correct plan is available.

## Changed dependencies

We designed this separate single-seed stress test after the program replications. A broken helper can triple a character before the edited wrapper sees it. Applying the predicted transformation verbatim then gives the wrong answer. The eight already working cases repeat in each condition. The main comparison uses the 24 cases that need repairs.

## Verification

At the [recorded revision](verification.json), a clean private clone replayed 3,536 episodes and reproduced the walkthrough byte for byte. All 266 project tests and 11 subtests passed locally and in the pinned Halo image. The upstream conventions suite reported 24 failures and 19 errors. The same test names failed or errored on the manifest base. The copy control and changed-dependency stress test came later. See [every checkpoint](RUNS.md) and the [reproduction commands](README.md).
