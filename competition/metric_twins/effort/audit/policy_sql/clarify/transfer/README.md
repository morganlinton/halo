# Does post-training add anything when the original model can ask the same question?

The first [one-example analysis](../README.md) gave a panel of seven different models one exact reply. That leaves a simpler explanation. Original Glimmer might do just as well with several attempts and the same help. We froze this comparison after inspecting the first interface swap analysis and before inspecting Variety predictions.

## What each model gets

Run original Glimmer, the three Projection adapters and the three Variety adapters separately. Each gets three greedy attempts with the identical helper, decoding and 256-token cap. Only the worked example changes across attempts. It shows a handoff bill, a repeated attempt's success or a conditional handoff cost. Candidates never mix across models. Each model gets at most one exact numerical answer to a concrete example. A Python simulation supplies it. No person has answered these questions. Model calls and the cap match. Actual lengths can differ.

Select using the [frozen rule](../README.md). Record all choices before evaluating them on the 24 scoring histories. Compare the first prompt alone, all three individual prompts, a vote without help, one random check averaged over 64 draws, and one targeted check. Report declines, wrong answers and correct answers over all requests. The availability bound assumes perfect selection among usable candidates. A reply can remove a query that was right on average, especially for interchangeable draws. Report those losses against voting.

## Primary comparison

The last six distinctions use new formulas for review charges, waivers, invoice comparisons, logging fees, shipping gates and retained bills. Neither training set contains a whole expression that solves one of these questions, even allowing either routing choice. The first two distinctions include familiar operations and are secondary. The layout, histories and question wording are new. We wrote the questions. They share an interface and reuse concepts.

Primary outcome is complete pairs after one targeted check, out of 12. Both meanings in both phrasings must pass all histories. Declines fail. Compare Variety with original Glimmer. Require wins in at least two seeds and a positive mean difference. Report the same comparison with Projection. Also report all 48 individual answers and the full 64-question result. Within Variety, call targeted checks useful only if on average they reduce wrong answers versus voting while retaining at least as many correct answers, and beat random checks on correct answers without increasing errors. Report all losses. This does not estimate human accuracy, time saved or production reliability. Do not replace the selected model using these results.

## Commands

The first command replays saved predictions locally. It requires the sibling studies' recorded weight hashes. The second block incurs H200 charges and needs the trained weights in a Modal volume. Use an unused output folder in that volume. No training runs here.

```bash
python -m competition.metric_twins.effort.audit.policy_sql.clarify.transfer.score competition/metric_twins/effort/audit/policy_sql/clarify/transfer/results > /tmp/transfer-check.json
cmp /tmp/transfer-check.json competition/metric_twins/effort/audit/policy_sql/clarify/transfer/results/report.json
```

```bash
export PYTHONPATH="$PWD" CELL_SOURCE=/tmp/clarify.tar.gz
git archive --format=tar.gz HEAD competition/metric_twins jinja-templates/muse-glimmer > "$CELL_SOURCE"
modal run --detach competition/metric_twins/effort/audit/policy_sql/clarify/transfer/modal_run.py::compare
```

## Optional human pilot

Before seeing the transfer predictions we fixed Variety seed 41 and twelve questions, one per primary distinction and routing choice. The two routes get opposite meanings. Wording alternates within each route. Order uses seed 451. This small pilot tests whether a person can supply the requested number and whether their reply changes which saved query survives. It does not estimate training gains. The original and simulated comparisons remain separate.

Open the generated HTML locally. Complete it before reading the results. A skipped reply counts as a declined recommendation. A case with no usable candidate also stays in the denominator. Only after completion does the page show expected answers and the number of questions solved across every scoring history. It makes no network calls. Reloading clears the session. Saving a response file is optional. It includes prior exposure, answers and elapsed times. No name is requested. The answers are embedded in the file, so this relies on participants avoiding the source and previous results. A local receipt cannot establish independent participation. Do not commit responses.

```bash
m=competition.metric_twins.effort.audit.policy_sql.clarify.transfer.pilot
python -m "$m" build /tmp/try-it.html
python -m "$m" score /tmp/replies.json
```
