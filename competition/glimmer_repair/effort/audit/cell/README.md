# Does one cell change what Glimmer learns?

A dashboard can give the right number for the wrong reason. We test whether a tiny worked example that rules out a competing interpretation helps Glimmer write SQL later, when the example is gone.

For each training question, enumerate binary logs in increasing row count. Find two logs one cell apart. The correct count stays fixed. The competing interpretation agrees on the first log and fails on the second. Keep the smallest row count admitting such a pair in this search space. SQLite and an independent Python calculation must agree. The competitor is the other question in the pair. These are synthetic alternatives motivated by observed mistakes, not predictions attributed to the model.

## Frozen comparison

Run the same pinned Halo Glimmer LoRA recipe with seeds 41, 42 and 43. Each arm gets the same 96 original examples and 96 new questions in the same order with identical SQL targets. Plain gets no worked example. Agree gets the ambiguous log and its correct count. Expose gets the diagnostic log and that same count. The last two arms must match total token counts. Plain has shorter inputs. All inference uses greedy decoding, seed 41 and 256 output tokens. No worked examples or competing queries appear at inference.

Primary measure is complete pairs out of 24 on six familiar distinctions expressed in new words across four new schemas. Two schemas split signals into a second table. Report flat and joined results separately. A pair passes only when both queries return the correct count on every fixture. Compare Expose minus Agree within each seed. Call the result encouraging only if positive on at least two seeds and positive on average. Report all scores, including ties and regressions. Seeds share questions and are not independent task samples.

Secondary checks cover 12 pairs combining conditions in ways absent from the new lessons, and the 10 previously used transfer pairs as a regression check. Use the 48 existing transfer databases for the latter. For new tasks use every one- and two-row binary history, the empty log, and 24 longer histories from RNG seed 47191. Test both single questions and complete pairs. Do not change prompts, fixtures or weights after looking at results. The official final quiz stays closed.

Prior work includes [small examples that explain wrong queries](https://pmc.ncbi.nlm.nih.gov/articles/PMC6705612/), [X-Data](https://ieeexplore.ieee.org/abstract/document/5447862/) and [distilled test suites](https://aclanthology.org/2020.emnlp-main.29/). The research question here concerns the effect of a matched one-cell intervention during supervised training. We make no priority claim.

## Run privately

From the checkout root with Modal configured, archive the frozen source and run one job per seed. Use a fresh volume name for an independent rerun. Each job requests one H200 and has a 45-minute timeout.

```bash
export CELL_SOURCE=/tmp/one-cell.tar.gz
git archive --format=tar.gz HEAD competition/glimmer_repair examples/sft/muse_glimmer halo jinja-templates/muse-glimmer scripts pyproject.toml > "$CELL_SOURCE"
for seed in 41 42 43; do
  modal run --detach competition/glimmer_repair/effort/audit/cell/modal_run.py::pilot --seed "$seed"
done
```

Download each seed's prompts, training summary and prediction JSONL files into directories 41, 42 and 43 under /tmp/cell. The CPU evaluator requires macOS or Linux with libseccomp. The [public-record comparison](FIELD.md) is a separate diagnostic.

```bash
m=competition.glimmer_repair.effort.audit.cell
python -m "$m.score" /tmp/cell > /tmp/cell.json
python -m "$m.demo" /tmp/cell.json /tmp/one-cell.html
```

For a dashboard integration, [check a query in CI](CHECK.md). The checker runs locally with no model or external service.

## Frozen comparison

Training and prediction used commit 36a1de53. Each row reports complete pairs. Flat and joined split the main score.

| Model | Familiar /24 | Flat /12 | Joined /12 | Combined conditions /12 | Earlier quiz /10 |
|---|---:|---:|---:|---:|---:|
| base | 14 | 9 | 5 | 7 | 1 |
| plain-41 | 13 | 7 | 6 | 8 | 6 |
| agree-41 | 11 | 5 | 6 | 4 | 5 |
| expose-41 | 10 | 5 | 5 | 3 | 5 |
| plain-42 | 16 | 8 | 8 | 10 | 6 |
| agree-42 | 16 | 7 | 9 | 10 | 6 |
| expose-42 | 8 | 4 | 4 | 6 | 6 |
| plain-43 | 15 | 8 | 7 | 10 | 7 |
| agree-43 | 14 | 6 | 8 | 10 | 7 |
| expose-43 | 10 | 6 | 4 | 7 | 6 |

Showing the counterexample hurt in all three runs. Expose solved 10, 8 and 10 of 24 pairs. Agree solved 11, 16 and 14. Plain solved 13, 16 and 15. Original Glimmer solved 14. The intervention missed the rule we set before training.

Ten of the thirteen lost points across seeds came from questions requiring a join. In seed 42, Expose filtered to successful receipts before asking which dispatch came first. On fixture 1-11 it counted one worker when the answer was zero. Agree got that case right. This describes a failure without establishing why training caused it. I would keep the tiny examples as dashboard tests.

Replay the [archived predictions](results) without a GPU. The report includes the first failing fixture per question. The [ranking audit](FIELD.md) uses different questions.

```bash
d=competition/glimmer_repair/effort/audit/cell/results
python -m competition.glimmer_repair.effort.audit.cell.score "$d" > /tmp/cell.json
cmp /tmp/cell.json "$d/report.json"
```
