# Predict the behavior, then test the repair

**Glimmer could predict the right answer and still declare the wrong repair finished.** On 24 harder installations it predicted the required behavior 21 times and finished zero repairs. A scripted check caught all 17 false stops in hindsight. The strongest scripted repair also worked with original Glimmer after a syntax adjustment. This study does not establish a general repair advantage from post-training.

Run the [two-minute example](demo.py) on CPU with `python -m competition.glimmer_repair.claims.act.forecast.demo`. The first transcript is recorded. The second uses a scripted repair.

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
| offset01 | 101b04ea | Changed helpers, original Glimmer with program prompt, and seed 137 reload. Both full adapter transcripts matched byte for byte. |

The [protocol](README.md) records the pinned Glimmer revision, Halo recipe, commands and decision rule. We specified the follow-up at e89dfc0d before reading primary predictions. The disagreement check followed the primary results and preceded scoring the direct controls. Nebius supplied seven reused GLM practice requests and eight new DeepSeek scope pairs. Local code supplied the teachers and grading rules. The original Glimmer row used the matched prompt. The reload study gives original Glimmer the same program interface. The contest reviewer remains unchanged.

## How much did the later decisions contribute?

We replaced all decisions after the program prediction with a fixed rule that copies the plan into every mismatching wrapper. Across the 720 visible attempts, every initial plan was equivalent to the requested behavior. Literal copying verified 717 and abstained on three. In those three the plan included a redundant replacement that exceeded the one-method edit limit. Dropping identity replacements brought the fixed rule to 720. We devised that simplification after inspecting the failures.

This narrows the claim. Glimmer learned to turn these requests into executable behavior. The original tasks provide little evidence that a learned repair policy adds value once the correct plan is available.

## Changed dependencies

We designed this separate single-seed stress test after the program replications. A broken helper can triple a character before the edited wrapper sees it. Applying the predicted transformation verbatim then gives the wrong answer. The eight already working cases repeat in each condition. The main comparison uses the 24 cases that need repairs.

### What went wrong

The request was to double each exclamation mark. Glimmer predicted two marks. It observed three, doubled them to six, observed six, marked both tools correct and stopped. The built-in tests contain no exclamation marks. Replacing groups of three with two fixes the actual behavior. The [recorded actions](offset_results/program-137.jsonl) include all successes and failures.

On the 24 changed installations requiring edits, direct and text prediction each verified four, comparison and program verified none. Program made 17 false stops and timed out seven times. Its 21 correct plans cover seven distinct requirements. On the eighth it changed only a colon after a Z. The [full table](RUNS.md) includes the eight working controls and the ordinary versions.

### Could an extra check prevent the false stops?

We designed the following checks **after** reading failures. Each uses observable evidence. The independent grader then scores its decisions. Withholding a stop earns no repair credit.

| Stop policy | False stops retained /20 | Verified finishes retained /37 |
|---|---:|---:|
| Original decisions | 20 | 37 |
| Require agreement with the prediction on the final probe | 2 | 35 |
| Also try nearby inputs | 1 | 35 |
| Also check the prediction character by character | 0 | 35 |

These are the 64 ordinary and tripling attempts together, including the repeated working controls. The [extra probes](results/challenge.json) duplicate characters, vary boundaries and try individual characters. Adjacent hashes exposed one partial repair. The remaining mistake reproduced the same wrong assumption in the prediction and patch. These requests apply independently to every character, so the full prediction must equal the concatenated single-character predictions. The colon prediction violated that condition. This last check does not apply to arbitrary requests. Even here a consistently wrong prediction can pass. Two [negative controls](test_adapt.py) demonstrate a shared misunderstanding and an untested three-character trigger. The extra probes retained all 720 earlier visible finishes.

### Does training explain the gain?

A [scripted repair](adapt.py) starts with the generated plan, infers how many copies each helper emitted from public observations, patches mismatches, probes again and can abstain. On the 24 tripling repairs it verified 21 using trained plans, abstaining on three. This assumes a narrow family of possible helper behaviors.

Original Glimmer exhausted the action budget on every dependency test under strict parsing. Its first proposals often included a return keyword and a second action. Removing these yielded 21 correct plans on the same 24 cases. Translating a function-style replace call into method syntax yielded 24. The same script then verified all 24. We chose these syntax conversions after reading the outputs and applied them to both arms. This [sensitivity check](results/format-audit.json) changes the parser and replaces later model decisions. It leaves the original scores intact. It shows why format compliance alone is a poor measure of reasoning.

## Changed helpers and CI policies

The [changed-helper quiz](transfer_results/comparison.json) used the same 72 installations at seeds 137, 181 and 223. Ordinary training verified 20, 22 and 19 finishes. Varied practice verified 9, 6 and 7. False stops fell from 85 to 71 across the three runs, while timeouts rose from 70 to 123. Neither arm solved a complete marker group. Original Glimmer timed out on every installation.

The [CI policy experiment](ci/results/summary.json) also missed its target. On 32 fresh cases repeated at seeds 307, 349 and 401, ordinary training recovered 1, 0 and 1 broken policies with the required evidence. Training on distinguishing tests recovered none. It preserved more working starts (38 versus 13 across seeds) and made more false claims (45 versus 40). See the [longer-history replay](ci/results/crosscheck.json) and the [scaled study design](scale/README.md).


## Reviewing other agents

We also used the predicted program to check the other agents’ saved repairs. On earlier tasks it caught 143 of 158 wrong stops and kept all 1,945 verified finishes. With changed helpers it caught 69 of 69 and withheld seven verified finishes. Original Glimmer also caught those errors after syntax normalization. It withheld 100 verified finishes on the earlier tasks and none on the changed helpers. These are repeated, retrospective attempts. See the [protocol, reversed controls and follow-up probes](REVIEW.md).

## Verification at the first reload

At the [recorded revision](verification.json), a clean private clone replayed all archived actions and reproduced the walkthrough byte for byte. Local and pinned Halo image project tests passed. The upstream conventions suite reported 24 failures and 19 errors. The same test names failed or errored on the manifest base. We also moved the saved traces outside the checkout and regenerated the score summaries there. The full training pipeline ran in separate jobs. We have not timed the complete script in a single clean GPU launch or checked general regressions on these adapters. See [every checkpoint](RUNS.md) and the [reproduction commands](README.md).
