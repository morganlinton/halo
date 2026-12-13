# Can Glimmer predict the answer before it sees the bug?

[Findings and run log](FINDINGS.md) · [All checkpoint scores](RUNS.md)

## Start here

Run the CPU demo from the checkout.

```sh
m=competition.glimmer_repair.claims.act.forecast
python -m "$m.demo"
python -m "$m.check"
```

The demo prints the actual failed repair and a scripted alternative. The check rebuilds the scores from saved actions, checks the manifest points and verifies the retrospective controls. To inspect the additional inputs and the parser sensitivity separately, run `python -m "$m.challenge"` and `python -m "$m.format_audit"`. The first passes only input strings to a black-box runner. Neither check changes the recorded model scores. Two negative tests in [test_adapt.py](test_adapt.py) show why agreeing with a prediction cannot prove completion. A shared misunderstanding and a bug triggered only by three adjacent digits both pass.

## Frozen protocol

Every task starts with passing but weak tests. No prompt gives the expected output. The model can write a string prediction on its first probe. It then sees both implementations run, marks mismatches, edits, probes again and checks before stopping. Nothing forces that sequence, corrects a guess or blocks a false stop. A wrong prediction stays visible in history.

Both arms learn from the same nine requirements, four installations each and 180 decisions. Seven requests reuse Nebius GLM practice prose. Two locally written requests reverse a normalization rule. Both arms learn the same comparison marks and edits without worked examples. Only predict writes the expected string on its first probe and sees that prediction in history. The control skips that string. Require formatted token totals within 5%. Use three new paired seeds, 137, 181 and 223, alternating order. Train ten Halo LoRA updates per fit. Decode greedily with seven actions, 48 tokens per action and batches of 16. Evaluate original Glimmer with adapters disabled.

The primary comparison counts verified finishes on the familiar 64 no-example installations. Require a gain in at least two seeds, a positive pooled gain and no increase in pooled false stops. Report separately whether predict exceeds the historical direct total of 131/192 and comparison total of 117/192. Those are descriptive thresholds. The earlier runs used different training, seeds, prompt and batching. The familiar quiz is development data.

Fresh diagnostics include 32 reversals, 16 deletion cases and the same 32 reversals with probe feedback withheld. Count both directions solved while editing exactly the necessary tools. Two reversal contexts use multi-character tokens. Deletion is absent from training. Predictions must precede observation. A supported finish requires a correct forecast, a final visible probe matching it on both tools, an explicit 00 CHECK, DONE and independent correctness. This measures an observable sequence. It cannot establish internal reasoning. The control can earn full verified credit without forecasting. Report all failures and seeds. Do not treat correlated variants as independent samples.

## Reproduce

Use the [pinned Halo image and Glimmer revision](../evidence/README.md) on one H200. The recipe reads only repository sources and public weights. Use an unused output directory outside the checkout. Each command below runs from the repository root.

```sh
m=competition.glimmer_repair.claims.act.forecast
out=$(mktemp -d)/study
python -m "$m.run" "$out" && python -m "$m.score" --root "$out" --record
```

The run writes adapters, configs, training hashes and raw actions. Scoring replays every action and independently executes the restricted Python repairs on private inputs. The job wrapper only provides Modal resources and periodic volume commits.

## Follow-up design

We specified a matched direct control and a second diagnostic before seeing the first study's predictions. Direct learns the same repairs and probes with a neutral prefix throughout. Compare adds mismatch flags. Predict adds the initial forecast to compare. Match all three token budgets within 5%. Direct runs in a separate job with the same pinned image, hardware, seeds and decoding.

Nebius DeepSeek supplied eight new pairs of scope requests in one conversation. Each pair contrasts removing one edge marker with removing all copies. With one marker at the specified edge, the correct example output is identical for both requests. Adding an internal copy separates them. For each ticket and installation we hold the code, requirement and private tests fixed across these two probes. Across the opposite requirements the installed helpers may differ, but the simple starting observation is identical.

Report verified finishes, false stops, pairs with both directions verified and cases where the example passes but a DONE claim fails private checks. Compare the two probe conditions within each checkpoint. The self-agreement diagnostic would accept a stop only after a passing check and a final visible probe whose two outputs equal the initial prediction. It has no access to the answer key. Count false claims it would accept and verified finishes it would block. This is retrospective filtering. It cannot repair anything or establish what the agent would do after a rejected stop.

```sh
python -m "$m.follow" "$out/follow" "$out" --fresh
python -m "$m.follow_score" --root "$out/follow" --record
```

Without `--fresh` the follow-up checks the first six adapters against archived hashes. For offline replay use `python -m "$m.score"`, `python -m "$m.audit"` and `python -m "$m.follow_score"`. The audit rebuilds the first two curricula and checks the training records.

## One-command checks

From the checkout root, replay the archived actions, execute the repairs, rebuild training data and check every recorded aggregate with Python and PyYAML.

```sh
python -m competition.glimmer_repair.claims.act.forecast.check
```

To train and evaluate all twelve adapters from scratch in the pinned image, use a new directory. This full research run takes longer than a short judging replay. The private jobs split it into six initial fits, three controls plus one pilot, and two replications. No model upload or tracking service is required.

```sh
bash competition/glimmer_repair/claims/act/forecast/reproduce.sh /tmp/glimmer-prediction-study
```

Build the offline walkthrough with `python -m competition.glimmer_repair.claims.act.forecast.view /tmp/forecast.html`. It displays saved actions and separates the private grader's counterexample from the model's observations.

## Searching for a smaller failing input

The secondary audit compares each final function with a reference expression for its ticket. It covers identity, literal prefix and suffix removal, and nonempty literal replacement. It treats strings as unbounded and compares the exported Python functions. The interaction harness separately limits input and output sizes. Unsupported methods get an explicit status unless the other function already proves a difference.

Each operation keeps only the pending part of a possible match. The checker passes emitted characters from the installed helper into the edited wrapper. At each candidate prefix it flushes both pipelines as if the string ended there. Unequal results give a counterexample. When the results agree, cancelling the shared emitted prefix leaves a remainder determined by the two flush strings. Revisiting that pair of states cannot reveal a new distinction. Breadth-first search therefore finds a shortest distinguishing string or exhausts the reachable pairs.

The alphabet includes every literal character and two fresh representatives. Mapping all other characters to these representatives commutes with the supported operations. Any unequal outputs can retain a differing position under some such mapping. The checker replays witnesses in Python and compares the reference against the ticket oracle there. Equivalence is relative to the encoded reference. A mistaken specification can still be wrong.

Run `python -m competition.glimmer_repair.claims.act.forecast.certify` to repeat the archived audit. This check uses the private reference after the run. It supplies no feedback to Glimmer and cannot improve its score.

The follow-up uses batches of 16 for the original suites and 24 for the new scope suite, consistently across arms. The direct control ran separately. The matched comparison and prediction fits ran together.

## Exploratory executable prediction

The first prediction seed sometimes copied the wrong characters. A separate pilot replaces the first quoted guess with a proposed string transformation. The restricted interpreter applies that transformation to the customer input before probing either implementation. The model sees its own computed prediction, even if wrong. It receives no answer key. This changes the prompt and the output representation. Keep it separate from the matched comparison.

Use the first scheduled seed, 137, with the same 180 practice decisions. Run only if at least 350 seconds remain after the follow-up. Report all four development suites. The first pilot used one seed on known tasks. The replication below retains the changed prompt. Reproduce in a separate unused directory.

```sh
python -m "$m.executable" run "$out/program-pilot"
python -m "$m.executable" score "$out/program-pilot" --record
```

## Can a second repair suggest a useful test?

This exploratory replay was designed after the first study and before scoring the direct controls. Start with each checked comparison-model stop. Use the direct model's final code at the same seed as a second proposal, even if it timed out. Exclude withheld observations. Flag disagreement on the public input. If the outputs agree, compare the two proposed wrapper expressions for each tool, take the shortest distinguishing input found and run both whole implementations on it. Only flag a difference that survives the installed helper. Skip unsupported expression comparisons. No reference output, helper source or private fixture guides input selection.

Report how many additional false stops and working repairs would be flagged for review. Equal answers can both be wrong. This costs a second model rollout and allows an extra black-box test outside the original action budget. It changes no model score. Replay with `python -m competition.glimmer_repair.claims.act.forecast.disagreement`.

## Score one checkpoint against original Glimmer

In the same pinned image, supply a local adapter directory containing its config and safetensors file. The evaluator records hashes, runs the base first and then the adapter with identical prompts and decoding, writes traces and replays the generated code. Use an unused output path. For the separate executable pilot append `--program` to use its interface for both models and score all suites.

```sh
python -m competition.glimmer_repair.claims.act.forecast.evaluate /tmp/new-scores /tmp/adapter
```

Export readable tickets, initial prompts, teaching conversations and a separate grading file with `python -m competition.glimmer_repair.claims.act.forecast.export /tmp/forecast-data --program`. The prompts use the matched interface. The optional flag includes the pilot training conversations. Keep grading files out of model inputs.

## Replicating the program pilot

After seeing seed 137, repeat the identical curriculum and interface at seeds 181 and 223. Run all three program checkpoints on the existing scope requests as a transfer diagnostic. The pilot and subsequent repeats are exploratory. Report all seeds, hidden-observation failures and any repairs rejected by the exact checker. Use the pilot output directory created above.

```sh
python -m "$m.repeat" run "$out/program-repeat" --pilot "$out/program-pilot"
python -m "$m.repeat" score "$out/program-repeat" --record
```

## Can the model adapt when its plan is the wrong patch?

We designed this stress test after the program replications. Freeze seed 137 for every arm. Use eight new requirements and four installations each. In the plain condition a broken helper leaves input unchanged. In the tripled condition it replaces each source character with three copies. Working helpers already satisfy the request. The initial prompt lists the possibilities and is identical across installations within an interface. A correct plan applied to a tripled result cannot fix it. A single allowed replacement can.

Count exact verified finishes on the 24 installations per condition needing at least one edit. Report all 32 as well. The eight working installations are identical across conditions. For program runs also check whether the proposed transformation itself is equivalent to the requirement and how often both plan and repair are correct. Original Glimmer uses the program interface. This is a single-seed stress test, separate from the earlier development study.

Supply a directory containing the four original seed-137 adapter folders with weights, configs and digests. The frozen stress launcher checks their hashes. The optional rehearsal repeats the program evaluation with the base adapter disabled and then the program adapter active.

```sh
python -m "$m.offset_run" /tmp/new-offset /tmp/weights --rehearse
python -m "$m.offset_score" --root /tmp/new-offset --record
```

## Could a fixed rule copy the plan?

After the program replications, we replayed the first generated plan and replaced every later decision with a fixed rule. Probe once, copy the expression into each mismatching wrapper, probe again and stop only after agreement and a passing check. Use visible observations only. If the tool refuses the edit or the result still disagrees, the policy can abstain. A second version drops literal replacements that substitute a string for itself. We added this simplification after inspecting the three abstentions. Both versions are retrospective diagnostics. Neither policy sees a private reference while acting.

The exact checker also handles chains of the supported literal operations in proposed plans. We check the final wrappers separately. A perfect plan tells us what the ticket requires. It does not tell us what the dependency has already done.

## Changed helpers

[Recorded scores](transfer_results/comparison.json) cover every seed. See the [interpretation](FINDINGS.md#changed-helpers-and-ci-policies).

Can two identical wrappers need different patches for the same request? We teach two groups the same nine requests. The ordinary group sees correct helpers and helpers that leave input alone. The varied group also sees helpers that double or quadruple the source character. Training examples use the observed intermediate value to select a repair, run the tools again and stop only after the outputs match and the check passes. Both groups use the program interface. Each has 180 decisions. The pinned tokenizer counts 71,332 and 71,540 tokens respectively.

The fresh quiz holds out six markers, both request phrasings, adjacent occurrences and repeat counts five and six. Each marker has two requirements crossed with six installations. The primary score counts markers where the model solves both requirements with both assignments of the fivefold and sixfold helpers. Maximum six per seed. Require more such groups in at least two seeds and in aggregate, with no increase in false stops across all 72 episodes per seed. Count unsupported equivalence checks separately and withhold a positive conclusion if either trained arm has any. Preserve all three seeds. A correct-plan teacher can solve the generated cases. No model results exist for this quiz. It tests transfer within a narrow operation family.

From the checkout in the same pinned image, use an unused output directory. Preparation runs on CPU. Each training invocation needs a GPU and performs two Halo fits. The last command independently replays all actions and reports the decision.

```sh
m=competition.glimmer_repair.claims.act.forecast
python -m "$m.adapt" /tmp/transfer
for seed in 137 181 223; do
  python -m "$m.transfer" --train /tmp/transfer --seed "$seed" || exit 1
done
python -m "$m.transfer" --verify /tmp/transfer
```
