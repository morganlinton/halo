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
python -m competition.glimmer_repair.effort.audit.policy_sql.clarify.transfer.score competition/glimmer_repair/effort/audit/policy_sql/clarify/transfer/results > /tmp/transfer-check.json
cmp /tmp/transfer-check.json competition/glimmer_repair/effort/audit/policy_sql/clarify/transfer/results/report.json
```

```bash
export PYTHONPATH="$PWD" CELL_SOURCE=/tmp/clarify.tar.gz
git archive --format=tar.gz HEAD competition/glimmer_repair jinja-templates/muse-glimmer > "$CELL_SOURCE"
modal run --detach competition/glimmer_repair/effort/audit/policy_sql/clarify/transfer/modal_run.py::compare
```

## Optional human pilot

Before seeing the transfer predictions we fixed Variety seed 41 and twelve questions, one per primary distinction and routing choice. The two routes get opposite meanings. Wording alternates within each route. Order uses seed 451. This small pilot tests whether a person can supply the requested number and whether their reply changes which saved query survives. It does not estimate training gains. The original and simulated comparisons remain separate.

Open the generated HTML locally. Complete it before reading the results. A skipped reply counts as a declined recommendation. A case with no usable candidate also stays in the denominator. Only after completion does the page show expected answers and the number of questions solved across every scoring history. It makes no network calls. Reloading clears the session. Saving a response file is optional. It includes prior exposure, answers and elapsed times. No name is requested. The answers are embedded in the file, so this relies on participants avoiding the source and previous results. A local receipt cannot establish independent participation. Do not commit responses.

```bash
m=competition.glimmer_repair.effort.audit.policy_sql.clarify.transfer.pilot
python -m "$m" build /tmp/try-it.html
python -m "$m" score /tmp/replies.json
```

## Results

With one exact simulated reply, original Glimmer solved 1 of 12 complete pairs. Variety solved 6, 6 and 4. Projection solved 4, 7 and 5. Both trained conditions beat original Glimmer each time. Variety failed the comparison with Projection. The means tied and Variety lost twice. Only six underlying distinctions drive this test.

Within Variety the targeted example passed the planned comparison. Across three runs of the same 48 requests, voting gave 85 correct answers and 59 wrong. Targeted replies gave 103 correct, 17 wrong and 24 declines. No vote that was right became a failure in either panel for any model. The random check averaged about 94 correct and 31 wrong across the three runs combined. The extra information comes from a simulation that knows the intended meaning. A real person could misunderstand the example. No human result is reported.

The primary panel has 48 requests and 12 pairs. Active uses the targeted example. Available is the hindsight ceiling.

| Model | Method | Correct | Wrong | Declined | Complete pairs |
|---|---|---:|---:|---:|---:|
| base | single-0 | 13 | 35 | 0 | 1 |
| base | single-1 | 19 | 29 | 0 | 0 |
| base | single-2 | 11 | 37 | 0 | 0 |
| base | vote | 17 | 27 | 4 | 0 |
| base | random_mean | 19.046875 | 17.03125 | 11.921875 | 0.671875 |
| base | active | 22 | 11 | 15 | 1 |
| base | available | 23 | 0 | 25 | 1 |
| projection-41 | single-0 | 22 | 26 | 0 | 4 |
| projection-41 | single-1 | 20 | 28 | 0 | 2 |
| projection-41 | single-2 | 25 | 23 | 0 | 4 |
| projection-41 | vote | 24 | 24 | 0 | 4 |
| projection-41 | random_mean | 25.34375 | 13.90625 | 8.75 | 4.0 |
| projection-41 | active | 26 | 12 | 10 | 4 |
| projection-41 | available | 27 | 0 | 21 | 4 |
| variety-41 | single-0 | 27 | 21 | 0 | 3 |
| variety-41 | single-1 | 31 | 17 | 0 | 4 |
| variety-41 | single-2 | 29 | 19 | 0 | 2 |
| variety-41 | vote | 27 | 21 | 0 | 2 |
| variety-41 | random_mean | 32.515625 | 9.578125 | 5.90625 | 3.515625 |
| variety-41 | active | 37 | 2 | 9 | 6 |
| variety-41 | available | 37 | 0 | 11 | 6 |
| projection-42 | single-0 | 23 | 25 | 0 | 2 |
| projection-42 | single-1 | 27 | 21 | 0 | 4 |
| projection-42 | single-2 | 24 | 24 | 0 | 4 |
| projection-42 | vote | 24 | 24 | 0 | 4 |
| projection-42 | random_mean | 28.28125 | 11.109375 | 8.609375 | 5.15625 |
| projection-42 | active | 31 | 6 | 11 | 7 |
| projection-42 | available | 31 | 0 | 17 | 7 |
| variety-42 | single-0 | 21 | 27 | 0 | 4 |
| variety-42 | single-1 | 30 | 18 | 0 | 4 |
| variety-42 | single-2 | 26 | 22 | 0 | 2 |
| variety-42 | vote | 27 | 21 | 0 | 4 |
| variety-42 | random_mean | 28.734375 | 12.0 | 7.265625 | 4.390625 |
| variety-42 | active | 32 | 10 | 6 | 6 |
| variety-42 | available | 33 | 0 | 15 | 6 |
| projection-43 | single-0 | 26 | 22 | 0 | 4 |
| projection-43 | single-1 | 26 | 22 | 0 | 3 |
| projection-43 | single-2 | 26 | 22 | 0 | 2 |
| projection-43 | vote | 29 | 19 | 0 | 4 |
| projection-43 | random_mean | 30.8125 | 10.390625 | 6.796875 | 4.8125 |
| projection-43 | active | 31 | 8 | 9 | 5 |
| projection-43 | available | 33 | 0 | 15 | 6 |
| variety-43 | single-0 | 23 | 25 | 0 | 1 |
| variety-43 | single-1 | 28 | 20 | 0 | 1 |
| variety-43 | single-2 | 24 | 24 | 0 | 2 |
| variety-43 | vote | 31 | 17 | 0 | 4 |
| variety-43 | random_mean | 32.609375 | 9.3125 | 6.078125 | 4.0 |
| variety-43 | active | 34 | 5 | 9 | 4 |
| variety-43 | available | 35 | 0 | 13 | 4 |


The full panel has 64 requests and 16 pairs.

| Model | Method | Correct | Wrong | Declined | Complete pairs |
|---|---|---:|---:|---:|---:|
| base | single-0 | 13 | 51 | 0 | 1 |
| base | single-1 | 26 | 38 | 0 | 0 |
| base | single-2 | 16 | 48 | 0 | 0 |
| base | vote | 22 | 38 | 4 | 0 |
| base | random_mean | 24.984375 | 23.953125 | 15.0625 | 0.671875 |
| base | active | 30 | 16 | 18 | 1 |
| base | available | 32 | 0 | 32 | 1 |
| projection-41 | single-0 | 31 | 33 | 0 | 4 |
| projection-41 | single-1 | 34 | 30 | 0 | 4 |
| projection-41 | single-2 | 37 | 27 | 0 | 5 |
| projection-41 | vote | 35 | 29 | 0 | 5 |
| projection-41 | random_mean | 40.1875 | 15.0625 | 8.75 | 7.171875 |
| projection-41 | active | 41 | 13 | 10 | 7 |
| projection-41 | available | 43 | 0 | 21 | 8 |
| variety-41 | single-0 | 41 | 23 | 0 | 5 |
| variety-41 | single-1 | 45 | 19 | 0 | 6 |
| variety-41 | single-2 | 42 | 22 | 0 | 3 |
| variety-41 | vote | 41 | 23 | 0 | 4 |
| variety-41 | random_mean | 46.515625 | 10.71875 | 6.765625 | 5.515625 |
| variety-41 | active | 51 | 4 | 9 | 8 |
| variety-41 | available | 51 | 0 | 13 | 8 |
| projection-42 | single-0 | 33 | 31 | 0 | 2 |
| projection-42 | single-1 | 37 | 27 | 0 | 4 |
| projection-42 | single-2 | 37 | 27 | 0 | 5 |
| projection-42 | vote | 35 | 28 | 1 | 4 |
| projection-42 | random_mean | 39.8125 | 14.375 | 9.8125 | 5.4375 |
| projection-42 | active | 44 | 8 | 12 | 8 |
| projection-42 | available | 44 | 0 | 20 | 8 |
| variety-42 | single-0 | 36 | 28 | 0 | 7 |
| variety-42 | single-1 | 44 | 20 | 0 | 6 |
| variety-42 | single-2 | 37 | 27 | 0 | 4 |
| variety-42 | vote | 42 | 22 | 0 | 7 |
| variety-42 | random_mean | 44.03125 | 12.703125 | 7.265625 | 7.6875 |
| variety-42 | active | 48 | 10 | 6 | 10 |
| variety-42 | available | 49 | 0 | 15 | 10 |
| projection-43 | single-0 | 34 | 30 | 0 | 4 |
| projection-43 | single-1 | 38 | 26 | 0 | 3 |
| projection-43 | single-2 | 39 | 25 | 0 | 3 |
| projection-43 | vote | 41 | 23 | 0 | 4 |
| projection-43 | random_mean | 43.40625 | 12.984375 | 7.609375 | 5.40625 |
| projection-43 | active | 44 | 11 | 9 | 6 |
| projection-43 | available | 46 | 0 | 18 | 7 |
| variety-43 | single-0 | 37 | 27 | 0 | 3 |
| variety-43 | single-1 | 42 | 22 | 0 | 3 |
| variety-43 | single-2 | 38 | 26 | 0 | 4 |
| variety-43 | vote | 46 | 18 | 0 | 7 |
| variety-43 | random_mean | 47.609375 | 10.125 | 6.265625 | 7.0 |
| variety-43 | active | 49 | 6 | 9 | 7 |
| variety-43 | available | 50 | 0 | 14 | 7 |
