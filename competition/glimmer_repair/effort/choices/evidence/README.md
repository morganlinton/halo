# When does a coding-agent comparison support a rollout?

This private follow-up isolates evidence selection. Describe observed rates, estimate under independent assignment, request a credible assignment design, or recover missing outcomes. The task asks which analysis is justified under stated assumptions. It does not estimate effect sizes or uncertainty.

## Protocol fixed before inference

Twelve fictional cases have two sides and two wordings per side. Six pairs change the goal. Six change the evidence. A lottery can concern assignment or a dashboard. A missing field can be irrelevant or essential. We wrote these narratives separately from the practice generator. They lack outside validation. Do not tune on them. The earlier reserved quiz stays separate.

The primary comparison subtracts shuffled from paired within each seed. A case passes only if all four actions are correct. Also report individual accuracy, each case, unsupported rollout estimates and unnecessary requests. Compare original Glimmer, ordinary single-turn training, shuffled two-turn conversations and matched two-turn conversations. All training arms use the same 144 supervised examples, eight updates and seeds 41–43. Shuffling rotates second turns between projects. It changes target order. Matched conversations always switch actions. Test prompts are single-turn with identical examples and greedy decoding. Report every seed even when worse. Three seeds and twelve dependent scenarios cannot establish broad superiority.

Spark 1.3 is a separate hosted reference. Four fresh playground batches each contain one item per case in shuffled order. Spark sees the same decision rules but has different inference settings and cross-item context. Treat the comparison as descriptive. Use only fictional cases and no reference answers. Keep hosted outputs out of training. Request a separate critique after prediction.

From the checkout root use Python 3.12 and the pinned Glimmer environment for training. Compare build output with frozen.json. Upload only the four JSONL inputs to the private training job. The model sees message content only.

```bash
m=competition.glimmer_repair.effort.choices.evidence
python -m "$m.build" /tmp/evidence
bash competition/glimmer_repair/effort/choices/evidence/run.sh /tmp/evidence /tmp/evidence-out
python -m "$m.score" /tmp/evidence-out
```

## Vocabulary stress test

We designed this secondary diagnostic while the primary job ran. It reuses all 48 decisions. First rotate every letter in the instructions, examples and answer key with no fixed points. Then replace the letters with short action names. Keep the order, evidence, decoding and adapters fixed. Report accuracy, invalid outputs, unchanged valid letters, unchanged decoded decisions and cases passed under all three formats. A drop can reflect format following or conflict with familiar mnemonic letters. It does not establish what the model internally understands. Never use this test to select among these seeds.

```bash
python -m "$m.transfer" /tmp/transfer.jsonl
bash competition/glimmer_repair/effort/choices/evidence/transfer.sh /tmp/transfer.jsonl /tmp/evidence-out /tmp/transfer-out
python -m "$m.transfer" /tmp/transfer-out --original /tmp/evidence-out
```

## Additional record checks

After ordinary seed 41 passed every original case, we added 16 pairs requiring reconciliation of assignment rules or records. Examples include duplicate IDs, overlapping exports, changes in endpoint definition and whether a hidden severity flag alters assignment probabilities. This exploratory challenge uses the original letters. Score both sides correct, individual accuracy and unjustified estimates. Each case has a rationale in audit_cases.py. No additional training or checkpoint selection uses these cases.

The transfer command now appends 32 new items after the unchanged 96 vocabulary prompts. The prefix matches transfer.sha256 and the complete input matches combined.sha256. The labels are our judgments under the stated assumptions. This closed task cannot establish general causal reasoning.

## Inspect the completed private runs

See [the full results](results/README.md). From the checkout root, rebuild the generated inputs and scores and open a standalone viewer of every Glimmer decision.

```bash
m=competition.glimmer_repair.effort.choices.evidence
d=competition/glimmer_repair/effort/choices/evidence/results
python -m "$m.verify"
python -m "$m.demo" "$d/original" "$d/transfer" /tmp/rollout-decisions.html
```

The CPU replay checks archived predictions and training metadata. It does not regenerate predictions or download weights. Reproducing training requires the pinned Halo image and Glimmer recipe in the parent project. For a remote job include the Halo source, scripts/training/sft.py, the Glimmer recipe and chat template, the existing Muse prediction and training entry points and the experiment scripts. Save outputs outside the checkout.

## Hosted reference status

Spark is pending. No hosted predictions or critique entered this experiment. To complete the reference, use four fresh Spark 1.3 sessions with the generated spark-1.txt through spark-4.txt prompts. Record settings and preserve each numbered response under the matching name in a separate directory. Run the scorer on a working copy of the original results with `--import-spark /path/to/responses`. This keeps the frozen Glimmer scores intact. Record any malformed responses and do not retry based on correctness. Request an independent review of ambiguous assumptions only after prediction. Keep that critique separate from the scoring key and training corpus.
