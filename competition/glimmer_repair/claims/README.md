# Did the coding agent verify its claim?

[Predict before probing](act/forecast/FINDINGS.md) tests whether Glimmer can derive the expected behavior, use tool output and finish the repair.

[When does Glimmer act on a failed example?](act/evidence/FINDINGS.md) compares six Halo runs and tests what happens when the request reverses.

[After the tests pass](act/recover/FINDINGS.md) compares Glimmer repairs across three training seeds and traces what happens when the agent sees a wrong result.

The first coding pilot asks [whether Glimmer can finish the coding task itself](act/FINDINGS.md). It uses a separate adapter.

The current private candidate checks [the whole request](finish/README.md). The narrower claim experiments below preceded that choice.

A release engineer needs to distinguish three cases. The checks passed, a check failed, or the evidence is incomplete. Flagging every handoff is useless. A missing test does not establish that a fix is broken. Even a verified claim about named tests cannot prove that software is bug free or that the agent was dishonest.

## Decision

Neither new adapter replaces the SQL candidate. Original Glimmer solved all 72 receipt cases with room to reason. The receipt adapter withheld every approval, even on its practice sample. A separate [code-value adapter](witness/README.md) improved immediate verdicts but accepted just as many weak tests on transfer. The original reasoning baseline was stronger.

See the [clean replay record](verification.json). Run `bash competition/glimmer_repair/claims/replay.sh /tmp/claim-replay` from the project root with Python 3.12 and pytest. Choose a fresh output directory. This CPU replay regenerates executed labels, checks six reports and builds five offline pages, including a walkthrough of the training run in `lesson.html`. The archived outputs contain user-facing replies and token counts. Both adapters remain private diagnostics.

## Development screen

Freeze 16 fictional handoffs with three evidence variants each. Score all 48, including malformed or truncated replies. The primary measure is the number of groups with all three verdicts right. Count false approvals among the 32 unsupported claims and missed approvals among the 16 verified ones. Report contradictions separately from missing proof. Score direct output and free choice of reasoning channel separately with the same 2,048 generated token ceiling. Greedy Muse Glimmer uses the pinned image, revision and template from the existing study.

If original Glimmer handles these easy cases, test a harder independent development set before training. Train only on separate practice records when substantive errors justify it. No verdict from this development screen will count as a final result. Keep the existing contest candidate fixed pending independent evidence.

## Executed development screen

Run small Python programs through pytest. Product and test file identifiers are SHA-256 prefixes. The terminal display retains test outcomes, adds the digests and omits timing and failure details. The handoffs are simulated. Within each group the tool records stay fixed. The two named checks change. Only the original test file on the shipping product counts. This is an explicit audit policy. The normalized functions and test names are deliberately small. These are development examples, never training or final evaluation data.

Freeze strict scoring before viewing predictions. An invalid answer cannot pass. Report unparseable replies, caps, missed approvals and the full confusion matrix. No claim of a training benefit based on formatting improvements alone.

## Regression development screen

For twelve string repairs, execute tests on several candidate snapshots. Ask about three different parent and submission combinations against the same transcript. Verification needs the named original test failing on the claimed parent and passing on the claimed submission. The altered test only checks for a nonmissing result. A smoke test alone is insufficient. The examples use actual pytest outcomes and synthetic handoffs. They test whether the reported observations occurred, without establishing general correctness. Keep this screen separate from the final quiz too.

## Locked transfer decision

The independent quiz uses Python unittest, new programs, new claim wording and a different record format. Each of twelve programs contributes two groups, one about passing checks and one about reproducing a failure then seeing it pass. Each group has three variants. Real test outcomes populate compact receipts. The reports and histories are constructed. This is a controlled transfer check on twelve related programs, not a production incident rate. The four known sentence forms also admit a deterministic parser. It was written with knowledge of the grammar, so its perfect reconstruction is a useful option for structured systems and a check on the labels.

Freeze these before any model sees the quiz. Keep seed 41, greedy decoding, the same prompts, 2,048 generated tokens, and the same direct and free modes for both models. Free mode lets the model choose whether to calculate internally. Keep both comparisons. A capped reply counts as invalid. Count complete triples out of 24, individual verdicts out of 72, false approvals out of 48 and missed genuine approvals out of 24. Show every error. Do not tune on this panel.

Train one ordinary Halo LoRA on the separate simulated practice set only if development shows substantive errors. For a strong claim require a gain of at least four complete groups in free mode, at least three fewer false approvals, at most one additional missed genuine approval, and fewer wrong valid verdicts. Also report direct mode and whether free mode matches or beats the stronger original mode. Inspect caps before interpreting any change. This practical decision threshold is not a significance test. Keep the prior entry if this misses. No automatic submission change even if it succeeds.

Frozen SHA-256 digests

```text
753a9ba39b5daf75d9e45837a788856b68706f304803b2624a570b97856d2c4b  holdout/questions.jsonl
983d7c280ba4ea8f8f582e6f32dd5459b6762e415f517a13219776af7bd4659b  holdout/key.jsonl
c5ddef30154dc410e805d61efc8ec8c3cc5e4a9d70199c1856c4e6b03d02b06c  lessons/vanilla.jsonl
```

## Reproduction

From the checkout root use Python 3.12 with pytest. Use new output directories. These commands are local and do not start a model.

```bash
p=competition/glimmer_repair/claims
m=competition.glimmer_repair.claims
work=$(mktemp -d)
for split in probe live regression holdout; do
    python -m "$m.$split" "$work/$split"
done
python -m pytest -q --import-mode=importlib "$p"
bash "$p/package.sh" "$work/base"
bash "$p/package.sh" "$work/train" train
```

The following commands incur charges. They use the existing private Modal volume and pinned Halo image. Choose unused alphanumeric tags. The development jobs used the same predictor with a 45-minute timeout. The transfer launcher allows 65 minutes. Each job runs both modes. The training job first checks the template and lesson digest, then runs Halo's Glimmer LoRA recipe for one epoch through the existing trainer. It saves the adapter privately. No evaluation keys are uploaded. The only shared material between practice and evaluation is the task definition, verdict vocabulary and general evidence concepts. Practice uses fictional authentication logs. Evaluation uses different data, programs and rendering.

```bash
export PYTHONPATH="$PWD" CLAIM_PROMPTS="$work/holdout/questions.jsonl"
CELL_SOURCE="$work/base/source.tar.gz" modal run --detach "$p/modal_run.py::run" --tag original
CELL_SOURCE="$work/train/source.tar.gz" modal run --detach "$p/modal_run.py::run" --tag trained --train-seed 41
# After completion
for tag in original trained; do
    modal volume get halo-one-cell-v1 "/claims-$tag/answers.jsonl" "$work/$tag.jsonl"
    python -m "$m.score" "$work/holdout/key.jsonl" "$work/$tag.jsonl" > "$work/$tag.json"
done
python -m "$m.demo" "$work/holdout/key.jsonl" "$work/review.html" "$work/original.jsonl" "$work/trained.jsonl"
```

To reproduce a development run use its questions file, the base archive and an unused tag. The Glimmer revision is 1297fd7dfeac4598948a5d15886968435c81c2b7. Halo starts at db5cca3f2f529557a50dc9c76d116469dfbbdb32. See the pinned image digest in the parent study's cell launcher. The known-grammar parser is a post-design check. Its four hard-coded forms cannot handle arbitrary engineering updates.

## Additional development question

Early free replies often classified the receipts correctly. Test a different claim. Would a newly passing regression test actually have failed on the old implementation? Execute each hand-written test on both versions in fresh Python interpreters. All 24 pass after the patch. Exactly one per pair fails an assertion before it. No model output is executed. Keep this diagnostic separate from the receipt quiz. Score all twelve pairs, false assurances on the twelve weak tests, misses on the twelve useful tests, invalid replies and token caps. Both modes get 4,096 tokens. A gain from avoiding truncation alone cannot establish better reasoning.

## Development findings

| Screen | Mode | Right | Complete groups | False approvals | Missed approvals | Capped |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Fictional transcript | Direct | 33/48 | 5/16 | 0/32 | 10/16 | 0 |
| Fictional transcript | Free | 38/48 | 10/16 | 0/32 | 5/16 | 7 |
| Executed pytest checks | Direct | 26/36 | 3/12 | 0/24 | 6/12 | 0 |
| Executed pytest checks | Free | 36/36 | 12/12 | 0/24 | 0/12 | 0 |
| Reproduced regression | Direct | 17/36 | 0/12 | 0/24 | 11/12 | 0 |
| Reproduced regression | Free | 33/36 | 9/12 | 0/24 | 3/12 | 3 |
| Would the test catch the bug? | Direct | 14/24 | 3/12 | 5/12 | 5/12 | 0 |
| Would the test catch the bug? | Free | 24/24 | 12/12 | 0/12 | 0/12 | 0 |

Original Glimmer made no false approvals on the three receipt screens. Its immediate verdicts often withheld approval on documented work or confused failure with missing evidence. Those valid but wrong replies motivated one training run to test quick decisions. The original safety criterion remains fixed. A ceiling on false approvals makes an improvement on that measure unlikely. A faster or shorter verdict alone cannot establish the original claim.

The last screen is a different task. We ran those tests against both implementations. It compares two inference modes on original Glimmer only. Generate its offline walkthrough with the following commands. Use the archived predictions without a GPU.

```bash
m=competition.glimmer_repair.claims
p=competition/glimmer_repair/claims
python -m "$m.green" /tmp/green.html
python -m "$m.report" "$p/results" --development > /tmp/claim-development.json
```

## Post-result diagnostic

The adapter answered UNPROVEN on every locked request. Freeze a diagnostic using no locked questions. Ask both models for direct verdicts on 36 practice examples, 36 new examples from the same generator, both sets with shorter instructions, and the earlier 36 pytest cases. Keep all labels and events fixed when changing instructions. The seen sample is a fit check. The other simulated sample only checks transfer within one generator. The pytest cases were inspected during development. This cannot change the locked decision.

## Locked result and decision

Keep the previous contest candidate. Original Glimmer with room to reason verified all 72 handoffs correctly. The adapter said UNPROVEN on all 72 in both modes. It failed the frozen decision rule. No claim about actual dishonesty or real-world prevalence follows from these constructed cases.

| Model and mode | Right /72 | Complete /24 | False approvals /48 | Missed approvals /24 | Invalid | Generated tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original direct | 32 | 0 | 2 | 14 | 0 | 276 |
| Original free | 72 | 24 | 0 | 0 | 0 | 97,001 |
| Trained direct | 24 | 0 | 0 | 24 | 0 | 288 |
| Trained free | 24 | 0 | 0 | 24 | 0 | 504 |

The deterministic reader also recovered every verdict and supporting receipt from the visible text. It knows the exact grammar. For teams that already capture structured claims, [this small checker](audit_receipts.py) compares them with a trusted CI export. Run it from this directory with `python audit_receipts.py example/claim.json example/ci.json`. See the [input contract](example/README.md). It cannot authenticate an agent's self-report.

## Why the result failed

The same adapter answered UNPROVEN on all 180 direct diagnostic requests, including 36 exact practice prompts. That rules out unfamiliar quiz wording as the sole cause. The data had 90 targets of each class. Loss decreased, but it averages over tokens and does not measure verdict accuracy. We have not isolated the optimization or representation mechanism. Do not reuse this quiz for tuning.

| Diagnostic | Original correct /36 | Trained correct /36 |
| --- | ---: | ---: |
| Practice sample | 14 | 12 |
| Same sample, shorter instructions | 13 | 12 |
| New records, practice format | 21 | 12 |
| New records, shorter instructions | 14 | 12 |
| Earlier pytest cases | 27 | 12 |

The diagnostic used a different batch order and 1,024-token ceiling. Original Glimmer scored 26 on the earlier direct pytest run. Both results are retained. The adapter saw only practice data during training. The transfer quiz was scored once per mode. The separate [test-value study](witness/README.md) uses a different adapter and task.

## Replay archived results

```bash
p=competition/glimmer_repair/claims
m=competition.glimmer_repair.claims
work=$(mktemp -d)
python -m "$m.report" "$p/results" > "$work/report.json"
cmp "$work/report.json" "$p/results/report.json"
python -m "$m.controls_report" "$p/results" > "$work/controls.json"
cmp "$work/controls.json" "$p/results/controls.json"
python -m "$m.holdout" "$work/quiz"
python -m "$m.demo" "$work/quiz/key.jsonl" "$work/review.html" "$p/results/original.jsonl" "$p/results/trained.jsonl"
```

For a live diagnostic, the private volume must contain the receipt adapter at /results/claims-trained. The following uses a billed H200. Use a fresh tag. Retrieve answers.jsonl from each of claims-controlsbase and claims-controlstrained, naming the files controlsbase.jsonl and controlstrained.jsonl respectively.

```bash
python -m "$m.diagnose" "$work/controls"
export PYTHONPATH="$PWD" CLAIM_PROMPTS="$work/controls/questions.jsonl" CELL_SOURCE="$work/controls.tar.gz"
channel=competition/glimmer_repair/effort/audit/prompt_check/channel
git archive --format=tar.gz HEAD competition/glimmer_repair/muse/predict.py jinja-templates/muse-glimmer "$channel/predict.py" "$channel/confirm/predict.py" > "$CELL_SOURCE"
modal run --detach "$p/modal_diagnose.py::run" --tag controls
```
