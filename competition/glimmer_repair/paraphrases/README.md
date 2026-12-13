# Does paraphrasing the same practice case improve consistency?

The fixed-receipt test found a wording that every candidate missed. That quiz is retired from model selection. This pilot uses four newly written training phrasings. The repeat and rephrase groups get the same vocabulary, receipts and SQL answers. In the repeat group, one receipt case always gets one wording. In the rephrase group, that same case gets all four. Each group is taught both as separate chats and as twins.

We draw four cases from each combination of three training layouts and four SQL styles. Each of the 48 cases appears four times in each condition. Each training wording occurs equally often within each combination. The regular arms contain 112,184 input and answer tokens each. The twin arms contain 111,992 each. Halo trains the four adapters from the pinned Glimmer base with seed 41.

The development quiz crosses eight new cases, two new layouts, both spending definitions and four unseen phrasings (64 questions). All variants of a case use the same four databases. The primary score counts cases where both meanings pass every phrasing on every database. Also compare the 32 individual wording pairs, whole and item accuracy, and failures. Compare rephrasing against repetition within each teaching method, and twins against regular training within each exposure condition. The untrained model answers the identical prompts.

Treat seed 41 as a pilot. A positive dev result for rephrasing is more fully correct cases than repetition, or, if tied, more correct pairs without a drop in whole-purchase accuracy. Repeat any promising comparison with seeds 42 and 43 before choosing a release. Use only development evidence for those decisions. A separate 128-question final quiz has two other layouts, four other question families, new products and later dates. Record candidate selection before evaluating on it.

Rebuild from the v2 practice corpus in the pinned Halo image. A local copy of the pinned tokenizer can be supplied with `--snapshot`.

```bash
python3 -m competition.glimmer_repair.spending_v2.data /tmp/practice
python3 -m competition.glimmer_repair.paraphrases.prepare /tmp/practice /tmp/paraphrase-study
GLIMMER_REPAIR_STUDY=/tmp/paraphrase-study modal run -d competition/glimmer_repair/paraphrases/modal_pilot.py::pilot
```

The first two commands prepare data. The last requests one billed Modal H200 for up to 45 minutes and writes four adapters and five sets of development predictions to a private Modal volume. It only mounts training files and development prompts from the study. The original base, training recipe and chat template use the same revisions as the earlier Glimmer runs.

After downloading the five prediction files, score them on a CPU machine with the SQLite sandbox.

```bash
python3 -m competition.glimmer_repair.paraphrases.score /tmp/paraphrase-study/dev /tmp/modal-predictions /tmp/modal-scores
```

## Modal pilot results

The [private Halo run](https://modal.com/apps/morgan-6065/main/ap-Wfe8vlp8zdnjgjv5NFonAU) used one H200. The app ran for 34 minutes 5 seconds, including model loading and inference. Each adapter took 22 updates with 32,952 supervised tokens. See the [raw predictions, scores and training logs](results/). Use `--seed` on the launcher and scorer for a new training repeat. Each launch uses a separate seed directory and incurs compute charges.

| Glimmer, seed 41 for training | Both meanings correct under all phrasings / 8 | Correct pairs / 32 | Individual answers / 64 | Runnable SQL / 64 |
|---|---:|---:|---:|---:|
| Original | 0 | 7 | 32 | 64 |
| Regular, repeated wording | 0 | 0 | 0 | 0 |
| Twins, repeated wording | 1 | 13 | 29 | 30 |
| Regular, varied wording | 0 | 0 | 0 | 0 |
| Twins, varied wording | 0 | 1 | 14 | 29 |

The pilot missed the criterion for advancing paraphrase training. Repeating the same wording with twins improved pair accuracy on one layout, but its individual accuracy fell below base. All four adapters failed every question on the layout that separates unit prices from quantities. In one prediction, the regular adapter looked for `unit_cents` on the units table. The schema puts that column on marks and the quantity on units.

We replayed the 197 invalid predictions in the same isolated worker with SQLite 3.45.1, recording the exception category for each query. The first error was a missing column in 142 cases, a missing table in 53 and syntax in two. This extra diagnostic leaves every original score intact. It motivates testing whether more varied table layouts help the model select columns correctly. These results cover one seed and two development layouts. The reserved final quiz has had no model inference.
