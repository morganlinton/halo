# Is the apparent training gain a prompt artifact?

Two results prompted this diagnostic. On the [new SQL layouts](../log_sweep/six/fresh/README.md), both models often added an unwanted column or dropped a setting. On the [integer quiz](../policy_sql/clarify/verifier/README.md), original Glimmer answered minus sixteen 180 times. The example in the prompt contains sixteen, ten and six. We saw these failures before designing this check. All questions here are reused. Keep the original scores, selection and interpretation visible. No model trains here.

## Matched interventions

* SQL. Move the repository and output requirement next to the question. Explicitly request exactly three columns and say the repository is a filter only. Keep the same two models, 64 questions and 128 scoring histories. Report complete pairs, individual successes, nonexecuting answers and runnable errors on both halves. Also count shape failures on the two small logs among executable queries.
* Arithmetic. Keep all ten models and the same 636 requests. In one version change only the worked example bills from 10 and 6 to 19 and 8, and their sum from 16 to 27. In a second remove the example entirely and replace “signed integer” with a plain instruction allowing negative numbers only when warranted. This second intervention changes two things. Measure exact matches, complete groups, invalid replies, changes in predictions, and counts of replies whose absolute value equals an old or new example bill or sum. Recheck downstream decisions with both sources.

Look for a shift toward the new numbers when only the worked numbers change. Compare each training condition with original Glimmer under the same prompt. Retain a claim of improvement on the integer quiz across prompts only if the condition beats original on complete groups in two seeds and on average under **each** prompt. Retain the automatic verification claim only if the same condition meets the prior downstream rule under each prompt. These comparisons describe sensitivity on reused items. They do not provide a fresh estimate of deployment performance.

Greedy decoding, the token cap, weights and isolated executor stay fixed. No answer or prediction from another prompt enters inference.

## Results

Moving the repository filter next to the question and explicitly requesting three columns changed the SQL result dramatically. Original Glimmer went from 0 to 31 correct out of 64. The selected adapter went from 4 to 39. Shape failures on the two small logs fell from 58 to 4 for original and from 56 to 1 for selected, counting only executable answers. On changed meanings the selected model got two more answers right but made one more runnable mistake. The earlier transfer rule still failed.

Changing only the worked example numbers changed 382 of 512 original Glimmer replies. Replies matching an old example number in magnitude fell from 345 to zero. Matches to a new example number rose from two to 332. Removing the example and rephrasing the sign instruction raised accuracy from 20 to 116. Under that same simpler prompt every trained model got at least 263 right. Single and Shuffled cleared the complete-group rule under every prompt. Twin failed it without the example.

No automatic verification condition met the earlier downstream rule across all prompts. In particular, with the simpler prompt the Shuffled verifiers retained 29, 25 and 26 correct Variety 41 answers against 27 for voting. Their lower error counts came with more declines. This test reuses questions after observing failures. The [backup switch](switch/README.md) tests relevance on new inputs.

The last three columns use the same 48 Variety 41 requests. The report includes original Glimmer as candidate source, full panels, individual SQL scores and all complete groups. Replies changed compares raw text with the original prompt.

| Model | Prompt | Complete /64 | Correct /512 | Invalid | Replies changed | Old numbers | New numbers | Correct SQL | Wrong SQL | Declined |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| base | original | 0 | 20 | 0 | 0 | 345 | 2 | 0 | 0 | 48 |
| base | renumber | 0 | 22 | 0 | 382 | 0 | 332 | 0 | 0 | 48 |
| base | plain | 0 | 116 | 0 | 442 | 1 | 11 | 15 | 1 | 32 |
| single-41 | original | 10 | 347 | 0 | 0 | 2 | 13 | 26 | 10 | 12 |
| single-41 | renumber | 13 | 349 | 0 | 25 | 3 | 16 | 26 | 10 | 12 |
| single-41 | plain | 9 | 332 | 0 | 96 | 0 | 11 | 25 | 8 | 15 |
| twin-41 | original | 3 | 303 | 0 | 0 | 0 | 15 | 22 | 9 | 17 |
| twin-41 | renumber | 3 | 308 | 0 | 13 | 0 | 15 | 22 | 9 | 17 |
| twin-41 | plain | 0 | 290 | 0 | 60 | 0 | 18 | 23 | 8 | 17 |
| shuffled-41 | original | 17 | 375 | 0 | 0 | 1 | 11 | 28 | 9 | 11 |
| shuffled-41 | renumber | 19 | 373 | 0 | 20 | 1 | 8 | 28 | 9 | 11 |
| shuffled-41 | plain | 14 | 357 | 0 | 71 | 1 | 12 | 29 | 10 | 9 |
| single-42 | original | 7 | 291 | 0 | 0 | 0 | 19 | 24 | 6 | 18 |
| single-42 | renumber | 8 | 297 | 0 | 20 | 0 | 17 | 25 | 7 | 16 |
| single-42 | plain | 8 | 293 | 0 | 98 | 1 | 15 | 23 | 9 | 16 |
| twin-42 | original | 15 | 369 | 0 | 0 | 0 | 19 | 26 | 10 | 12 |
| twin-42 | renumber | 15 | 371 | 1 | 31 | 0 | 15 | 26 | 10 | 12 |
| twin-42 | plain | 9 | 341 | 0 | 84 | 0 | 18 | 25 | 10 | 13 |
| shuffled-42 | original | 7 | 306 | 0 | 0 | 0 | 17 | 27 | 9 | 12 |
| shuffled-42 | renumber | 7 | 300 | 0 | 18 | 0 | 18 | 28 | 8 | 12 |
| shuffled-42 | plain | 4 | 291 | 0 | 89 | 0 | 20 | 25 | 10 | 13 |
| single-43 | original | 2 | 314 | 0 | 0 | 1 | 6 | 23 | 11 | 14 |
| single-43 | renumber | 3 | 316 | 0 | 17 | 1 | 6 | 23 | 11 | 14 |
| single-43 | plain | 0 | 263 | 0 | 106 | 0 | 10 | 24 | 8 | 16 |
| twin-43 | original | 2 | 273 | 0 | 0 | 2 | 17 | 23 | 7 | 18 |
| twin-43 | renumber | 3 | 265 | 0 | 40 | 1 | 18 | 23 | 7 | 18 |
| twin-43 | plain | 2 | 266 | 2 | 157 | 0 | 19 | 23 | 8 | 17 |
| shuffled-43 | original | 24 | 352 | 0 | 0 | 3 | 11 | 26 | 10 | 12 |
| shuffled-43 | renumber | 19 | 344 | 0 | 22 | 3 | 11 | 26 | 10 | 12 |
| shuffled-43 | plain | 17 | 336 | 0 | 116 | 4 | 13 | 26 | 8 | 14 |

## Replay or regenerate

Run the first block from the checkout root with Python 3.12 and the isolated executor prerequisites. The remaining block incurs H200 charges. It expects the same pinned image, selected adapter and nine verifier adapters in the original study volume. Use a fresh output path. The inference archive contains only the predictor and chat template. Supply only generated prompts. Copy the output JSON and JSONL files from prompt-check-v1 or switch-check-v1 into the corresponding results directory before scoring a live run.

```bash
m=competition.glimmer_repair.effort.audit.prompt_check
p=competition/glimmer_repair/effort/audit/prompt_check
python -m "$m.score" "$p/results" >/tmp/prompt-report.json
python -m "$m.switch.score" "$p/switch/results" >/tmp/switch-report.json
```

```bash
export PYTHONPATH="$PWD" CELL_SOURCE=/tmp/check-source.tar.gz CHECK_QUESTIONS=/tmp/check-questions.jsonl
git archive --format=tar.gz HEAD competition/glimmer_repair/muse/predict.py jinja-templates/muse-glimmer > "$CELL_SOURCE"
python -m "$m.design" "$CHECK_QUESTIONS"
modal run --detach "$p/modal_run.py::compare"
python -m "$m.switch.design" "$CHECK_QUESTIONS"
modal run --detach "$p/modal_run.py::compare" --study switch
```

Build the offline example explorer with the command below. It includes every question and training run. The opening example was chosen after scoring.

```bash
python -m competition.glimmer_repair.effort.audit.prompt_check.demo /tmp/example.html
```
