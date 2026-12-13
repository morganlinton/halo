# Nebius wording pilot

On December 2, 2026, one Nebius Token Factory Playground request to `zai-org/GLM-5.4` produced six pairs of spending questions. The request used temperature 1 and a limit of 1,800 output tokens. Nebius received the [prompt](prompt.txt) with product and month placeholders. SQLite supplied the answers locally. The billing page had yet to post a charge when checked.

The [draft](nebius-draft.json) preserves the twelve questions. The [reviewed wording](reviewed.json) edits four. In pairs three and five the item question now asks explicitly for a monetary amount. The receipt wording in pairs one and five was edited for clarity. The review covered purchase date, total spending, and whether to include the other goods on a qualifying receipt.

From the checkout root, rebuild the practice data in two new directories.

```bash
python3 -m competition.glimmer_repair.spending_v2.data /tmp/glimmer-repair-v2
python3 -m competition.glimmer_repair.wording_pilot.pilot build /tmp/glimmer-repair-v2 competition/glimmer_repair/wording_pilot/reviewed.json /tmp/glimmer-repair-wording
```

The second command reads only training records and their fixtures. It exports 72 pairs with original wording in `balanced_original` and the same 72 pairs with reviewed wording in `balanced_new`. Each directory contains regular and paired training files. Both twins in a pair use the same SQL style. The builder checks each answer on all four fixtures, for 576 comparisons with the reference SQL.

In the first January 2070 practice case, covers account for $566.86 on the mixed receipts. The full value of those receipts is $827.28. On the coincidence fixture both answers are $3.10.

The earlier Glimmer studies used different practice sets and quizzes. Compare the four groups below on their shared quiz.

## Frozen Glimmer comparison

The December 2 follow-up compares original and reviewed wording under both regular and twin training, with a fresh adapter per group and seed (41, 42, 43). All four groups train on the same 144 questions in meaning and the same SQL targets. Each takes eight updates. Each model answers individual questions using the same prompt, greedy decoding and a 256-token limit.

The new quiz crosses two unseen database layouts with four independently written question families, with three pairs per combination. It uses new products and months. Each of the 24 pairs has four fixtures. The primary score counts pairs where both answers pass on all four fixtures. Compare twins with regular training within each wording group at every seed. Compare reviewed with original wording within each training method. Report both spending scopes separately, including whole purchases at seed 43. Score the untrained model once on the same quiz.

Rebuild the experiment on CPU, then run the comparison in the pinned Halo image on one H200. The GPU runner verifies the rendered inputs, trains all twelve adapters before quiz inference and saves each set of predictions. Use absolute paths to new output and scratch directories.

```bash
python3 -m competition.glimmer_repair.wording_pilot.quiz /tmp/glimmer-repair-v2 /tmp/wording-experiment
bash competition/glimmer_repair/spending_v2/run.sh /tmp/wording-experiment/inputs /tmp/wording-results /tmp/wording-scratch balanced_original balanced_new
```

Score the saved predictions on CPU after the job finishes.

```bash
python3 -m competition.glimmer_repair.wording_pilot.report /tmp/wording-experiment/quiz /tmp/wording-results
```

## Results on the fresh quiz

Untrained Glimmer solved 6 of 24 pairs. Each entry below is a count of pairs with both SQL answers correct on every fixture.

| Training questions | Teaching method | Seed 41 | Seed 42 | Seed 43 |
|---|---|---:|---:|---:|
| Original | Regular | 10 | 4 | 4 |
| Original | Twins | 6 | 3 | 0 |
| Reviewed Nebius | Regular | 6 | 15 | 13 |
| Reviewed Nebius | Twins | 8 | 13 | 14 |

With reviewed questions, twins gained two pairs over regular training at seed 41, lost two at seed 42 and gained one at seed 43. With original wording, regular training led at every seed. All twelve adapters trained for eight updates on precisely 12,354 supervised answer tokens. Across the four groups, total input and answer tokens differed by at most 1.2%.

With seed 43 held fixed, the twin adapter answered 1 of 24 whole-purchase questions correctly with original wording and 17 with reviewed wording. Executable queries rose from 21 to 48 out of 48, while item-only answers rose from 11 to 21. The reviewed-wording adapter still returned a wrong number on 10 questions. The study has three training seeds, four quiz wording families, two layouts and one spending distinction. All seeds used the same 24 pairs. The grader measured SQL correctness, without estimating model confidence.

The [score breakdown](results/comparison.json) includes single-question accuracy, pass counts by spending scope, false clarifications, invalid SQL, wrong results, and exactly which pairs each comparison gained or lost. The [trainer counts](results/token-counts.json) and [private Hugging Face job](https://huggingface.co/jobs/morganlinton/6b10bd5b2568543f63de4780) record the run. The H200 ran for 2,936 seconds, about $4.08 at $5 per hour. The adapters are in the private job bucket.

## A receipt example from the quiz

The March 2100 rivet case asks how much customers paid at checkouts involving rivets. On its mixed fixture, Glimmer's original SQL filtered every other product out before adding the charges. It returned 21,805 cents, the correct answer to the item-only twin. The complete receipts totaled 29,349 cents. Both seed-43 adapters trained with reviewed wording solved both questions on all four fixtures. This case illustrates the spending error the quiz catches. The table above compares methods across the whole quiz.

All 16 local When should a coding agent say “done”? tests passed. The Halo Hopper image reproduced the frozen quiz and training files on CPU and passed Ruff. Across the Halo conventions checks and their retry, 765 passed and four were skipped. Nine needed an online retry for missing Ling configuration files. One GPT-OSS routing check still failed under emulation, as it did on the unmodified Halo base in the earlier comparison.
