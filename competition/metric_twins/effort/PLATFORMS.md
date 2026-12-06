# Platforms used

## Predict before probing

The [run log](../claims/act/forecast/FINDINGS.md) covers twelve Halo LoRA fits across three private Modal H200 jobs. The first trained six comparison and prediction adapters. The second added three direct controls and one program pilot. The third repeated the program fit twice. A fourth H200 job evaluated five configurations on changed helpers and repeated the two suites with the program adapter disabled and enabled. CPU verification checks replay in the pinned Halo image. Nebius DeepSeek V4.1 Flash 1017 fast generated eight scope pairs in one Playground call capped at 8,192 output tokens. Seven practice requirements reuse earlier GLM wording. Local code generated labels and grading inputs. These adapters remain separate from the selected reviewer.

## Acting on tool output

For the [coding study](../claims/act/evidence/FINDINGS.md), five private Nebius Token Factory Playground calls produced three usable batches. Two GLM-5.4 calls yielded 18 practice requests. Three DeepSeek V4.1 Flash 1017 fast calls yielded 16 primary quiz requests and 16 reversal requests. One reply from each endpoint was empty. Each request allowed 8,192 output tokens. We retained the prompts, accepted wording, edits and displayed model aliases. The provider did not expose an immutable revision. Local code supplied all labels and checked the repairs.

On Modal, one H200 launch failed before training. A second ran six Halo fits and 1,280 evaluation episodes. Two further H200 jobs loaded the six saved adapters and the original model for 448 reversal episodes each, first with and then without the expected output. One CPU job checked replay, tests and lint in the pinned Halo image. No partner service judged correctness. These are secondary experiments, separate from the selected reviewer.

## Coding workflow comparison

Halo trained the adapters with its Muse Glimmer LoRA recipe. The [experiment instructions](README.md) pin the base model, Halo revision and Hopper image. The [generator](workflows.py) creates fictional logs, question templates and reference SQL locally. No hosted text generator supplied the final training rows.

Hugging Face Jobs ran twenty-six single-H200 jobs for this experiment. The [decision pilot](choices/README.md) is exploratory and separate from the original held-out result. The durations below are provider running seconds, including setup. They total 27,059 seconds. Some jobs only evaluated models. The [held-out report](held_out/README.md) and [clean replay](held_out/verification.json) contain the final evidence.

| Job | Seconds | Purpose |
|---|---:|---|
| coding-workflows-v1 | 1,281 | Train and compare ordinary and paired adapters |
| coding-wording-v1 | 790 | Change wording while keeping logs fixed |
| coding-keys-v2 | 2,911 | Test identifier practice |
| coding-fields-v2 | 1,149 | Check field descriptions |
| coding-release-rehearsal-v1 | 494 | Reload, retrain and check ARC-Easy |
| coding-reserved-v1 | 1,435 | Score the frozen comparison |
| coding-clean-verification-v1 | 773 | Repeat scoring from clean source files |
| coding-transfer-control-v1 | 941 | Train shuffled controls and test repeated executions |
| coding-agent-choices-v1 | 104 | Original predictions, then stopped on missing training entry point |
| coding-agent-choices-v2 | 661 | Repeat original predictions, train two direct adapters and check answer examples |
| coding-agent-menu-v1 | 617 | Exchange labels, train two calculator adapters and evaluate both wordings |
| coding-evidence-v1 | 1,290 | Train nine Glimmer adapters and score the [evidence study](choices/evidence/results/README.md) |
| coding-evidence-transfer-v1 | 471 | Reload all nine and change the decision vocabulary and records |
| coding-coverage-v1 | 2,578 | Train 15 adapters and score [record coverage](choices/coverage/results/README.md) |
| coding-coverage-switch-v1 | 1,738 | Reload all 15 and test changed questions, worked examples and the build illustration |
| coding-eligibility-v1 | 195 | Score original Glimmer and train one adapter before an argument error |
| coding-eligibility-v2 | 1,461 | Repeat the baseline, train nine adapters and score [field eligibility](choices/coverage/eligibility/results/README.md) |
| coding-events-v1 | 1,189 | Train six adapters and compare [event naming](choices/coverage/events/results/README.md) with direct decisions |
| coding-events-hidden-v1 | 206 | Reload three event adapters and compare visible and hidden goals with original Glimmer |
| coding-independent-v1 | 1,230 | Train six adapters and compare them with three saved adapters and original Glimmer on the [larger hidden quiz](choices/coverage/events/independent/results/README.md) |
| coding-neither-v1 | 1,651 | Train six adapters and compare extra [neither practice](choices/coverage/events/independent/neither/results/README.md) with balanced practice, three saved controls and original Glimmer |
| coding-routing-audit-v1 | 1,133 | Compare prompts on both quizzes and retrain the selected Halo recipe. See the [audit](audit/results/README.md). |
| coding-routing-control-v1 | 776 | Replay all three saved shuffled adapters on both quizzes with both prompts |
| coding-routing-repeat-v1 | 507 | Complete the [worked comparison](audit/COMPARISON.md) across seeds |
| coding-routing-prospect-v1 | 394 | Test three frozen logs on [fresh predictions](audit/witness/PROSPECT.md) |
| coding-scope-v1 | 1084 | Train four adapters on [event scope](audit/witness/SCOPE.md), then compare with base and four saved adapters |

## Earlier experiments

These experiments informed the design. Their adapters, generated wording and development scores are separate from the coding workflow result.

- **Nebius Token Factory.** One Playground request to `zai-org/GLM-5.4` drafted six pairs of spending questions. We edited four of the twelve questions. SQLite supplied the answers. The [wording pilot](../wording_pilot/README.md) records the prompt, draft, edits and comparison. The service model identifier is the most specific version recorded.
- **Modal.** One CPU check passed 576 fixture comparisons on 72 practice pairs. The workspace records also show an image build and 12 apps across four H200 studies. The [paraphrase pilot](../paraphrases/README.md) trained four adapters. The layout study trained twelve across three completed jobs and stopped one download. The [column study](../columns/README.md) trained six across three jobs. The [units study](../units/README.md) trained nine across three completed jobs and stopped one download. That makes 31 adapters across ten completed training jobs. The image build and stopped attempts are excluded from that training count.
- **Hugging Face Jobs.** Nine earlier jobs recorded 12,095 running seconds in total, including a failed smoke attempt and the transfer evaluation.

## Testing archived predictions

Nebius Token Factory supplied two four-call test logs through Playground, one each from zai-org/GLM-5.4 and deepseek-ai/DeepSeek-V4.1-Flash-1017-fast. Recovery attempts are documented in the experiment record. Neither model saw candidate SQL or supplied training labels. See the [protocol, retries and measured coverage](audit/witness/README.md).

## Modal follow-up

Three Modal H200 jobs trained nine Glimmer adapters with Halo and generated 920 answers including the base comparison. A fourth H200 job generated 132 answers across eleven models for the public-record audit. SQLite scored both studies locally. See the [one-cell study](audit/cell/README.md) and [ranking audit](audit/cell/FIELD.md).

## Further Modal comparisons

After the one-cell studies, 18 Modal H200 jobs trained 39 Glimmer adapters with Halo. Nine more H200 jobs evaluated saved weights. Together the completed jobs produced 39,536 response records, including controls, repeated questions, missing replies and regression checks. One further H200 launch failed before training. Eleven CPU jobs checked code or replayed results in the pinned image, including a replay that stopped on a SQLite version difference. SQLite also ran locally. See the [study index](audit/STUDIES.md), [fresh fallback comparison](audit/prompt_check/channel/confirm/README.md) and [image checks](audit/retry_lab/image_checks.json). The counts include both sides of each comparison. The original selected candidate was trained on Hugging Face Jobs.

## Completion claims

Nine private Modal H200 jobs supported the [completion study](../claims/README.md). Four screened original Glimmer. Two ran Halo LoRA training for 15 steps each with 270 examples per run. The other three ran original receipt inference, fit diagnostics and the fresh code-value comparison. Together these jobs recorded 1,288 replies including repeats, both modes and incomplete replies. The local generators ran pytest, unittest and Python assertions. Two separate Modal CPU jobs checked the replays in the pinned Halo image. The two adapters remain separate from the selected SQL model.

## Did the agent finish?

Six additional private Modal jobs each used one H200 for the [whole-request study](../claims/finish/FINDINGS.md). Halo trained five Glimmer LoRA adapters. Two changed answer order. Three used varied practice with different seeds. Each saw 270 records in 15 updates. The jobs also ran original and longer reasoning controls, temporary Git and Python examples, a general check and independent reloads. The archive holds 3,392 prediction records including repeats and controls. The clean paired command took 531.650 seconds inside the confirmation container including the first download. See [timings](../claims/finish/results/confirm/elapsed.tsv) and [outputs](../claims/finish/results/).

Hugging Face hosted Glimmer and ARC-Easy. Nebius contributed to earlier experiments described above. The whole-request study used synthetic practice and evaluation records authored with OpenAI GPT-6. Local Git and Python supplied executable observations. No Nebius output supplied a completion label.

One additional Modal CPU job checked the private candidate in the pinned Halo image. The [verification record](../claims/finish/verification.json) includes the passing project tests, matching offline pages and the outstanding Halo convention failures.

## Coding repairs

Three further private Modal H200 launches supported the [coding pilot](../claims/act/FINDINGS.md). One compared original Glimmer with a new Halo adapter trained for 11 updates on 198 next actions. A transfer launcher failed before inference. Its replacement compared the same models with and without an automatic stop check on two-file tasks. The private volume retains the checkpoint. Local Python replay checked generated files and tested a retrospective diagnostic. This pilot used no Nebius-generated records.

## After the tests pass

Five private Modal jobs each used one H200. The first trained six Halo adapters and ran the primary comparison. The second tested hidden dependencies. The third trained three runtime adapters and compared them with the earlier models. The fourth removed the probe reminder and checked transfer. The fifth compared predictions and reminders. Each training run used 216 examples and 12 updates. All generation used Glimmer. The [results and commands](../claims/act/recover/README.md) include the controls and failures. No external teacher supplied solutions.

Two Modal CPU launches covered verification. The first stopped during archive setup. The retry ran the project tests, all repair replays and the upstream conventions suite on both revisions for comparison. See the [verification record](../claims/act/recover/verification.json) for the matching upstream failures.

## Repair and version studies

The [December ledger](../claims/act/forecast/DECEMBER.md) covers subsequent Modal and Hugging Face training, Nebius generation and Linkup source discovery.

Linkup also supplied 2,297 searches for the [Python version checks](../claims/act/forecast/boundaries/README.md). The December ledger separates retrieval costs from training and records the incomplete Modal runs.
