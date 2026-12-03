# Does paraphrasing the same practice case improve consistency?

The fixed-receipt test found a wording that every candidate missed. That quiz is retired from model selection. This pilot uses four newly written training phrasings. The repeat and rephrase groups get the same vocabulary, receipts and SQL answers. In the repeat group, one receipt case always gets one wording. In the rephrase group, that same case gets all four. Each group is taught both as separate chats and as twins.

We draw four cases from each combination of three training layouts and four SQL styles. Each of the 48 cases appears four times in each condition. Each training wording occurs equally often within each combination. The regular arms contain 112,184 input and answer tokens each. The twin arms contain 111,992 each. Halo trains the four adapters from the pinned Glimmer base with seed 41.

The development quiz crosses eight new cases, two new layouts, both spending definitions and four unseen phrasings (64 questions). All variants of a case use the same four databases. The primary score counts cases where both meanings pass every phrasing on every database. Also compare the 32 individual wording pairs, whole and item accuracy, and failures. Compare rephrasing against repetition within each teaching method, and twins against regular training within each exposure condition. The untrained model answers the identical prompts.

Treat seed 41 as a pilot. A positive dev result for rephrasing is more fully correct cases than repetition, or, if tied, more correct pairs without a drop in whole-purchase accuracy. Repeat any promising comparison with seeds 42 and 43 before choosing a release. Use only development evidence for those decisions. A separate 128-question final quiz has two other layouts, four other question families, new products and later dates. Record candidate selection before evaluating on it.

Rebuild from the v2 practice corpus in the pinned Halo image. A local copy of the pinned tokenizer can be supplied with `--snapshot`.

```bash
python3 -m competition.metric_twins.spending_v2.data /tmp/practice
python3 -m competition.metric_twins.paraphrases.prepare /tmp/practice /tmp/paraphrase-study
METRIC_TWINS_STUDY=/tmp/paraphrase-study modal run -d competition/metric_twins/paraphrases/modal_pilot.py::pilot
```

The first two commands prepare data. The last requests one billed Modal H200 for up to 45 minutes and writes four adapters and five sets of development predictions to a private Modal volume. It only mounts training files and development prompts from the study. The original base, training recipe and chat template use the same revisions as the earlier Glimmer runs.

After downloading the five prediction files, score them on a CPU machine with the SQLite sandbox.

```bash
python3 -m competition.metric_twins.paraphrases.score /tmp/paraphrase-study/dev /tmp/modal-predictions /tmp/modal-scores
```
