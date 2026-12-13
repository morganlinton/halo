# Prospective repeat of the ten-row fallback rule

The [first replay](../ROUTING.md) identified a promising rule on reused answers. Freeze it here. Ask the selected ordinary SQL adapter first. Run its answer on the previously selected alternative ten-row log. Keep a match. Otherwise use a fresh long answer from original Glimmer, even if that answer fails. The check needs trusted expected results on one example for each metric. It sees no scoring history. No choice depends on any long answer.

Use precisely the same ten attempts and the same eight changed meanings. Hold out two new physical layouts, two new phrasings per meaning and 128 new scoring histories per layout. The layouts share structure with earlier ones. Each answer must pass all histories. Each complete pair requires both meanings in both phrasings on one layout. The 32 requests share four distinctions. This tests repeatability under a limited shift. It is not an independent human evaluation or a new set of concepts.

Generate short direct answers with a 1,024-token cap for both original and selected. Generate the long fallback independently for every request using original Glimmer, free recipient choice and an 8,192-token cap. Use the same seed, questions, greedy decoding, batch size, model revision, chat template and adapter as before. Count all generated tokens from the short run plus the long runs a route uses, including incomplete outputs. This simulates a deployment. The experiment itself pays for every comparison.

Compare selected first with long alone by the original rule. Require fewer generated tokens, at least as many correct individual answers and complete pairs, no more runnable errors and more correct answers than expected under uniformly random retries of equal count. Report gains, losses, invalid outputs and every retry. Compare original first with the same exact check. Claim that training adds value to routing only if selected first also matches or exceeds that control on both accuracy measures with no more runnable errors or generated tokens, improving at least one. Repeat the comparison with an execution-only check to show the value of the trusted numbers. Report every outcome. No further tuning on these items.

The alternative log is panels()[0][77] in the earlier fresh design. Generate scoring histories with sample(i, False) for i from 50000 through 50127. Use independent Python arithmetic and check it with reference SQL. No answer keys enter generation.

## Reproduce

The first command block replays archived predictions locally. The second incurs a Modal H200 charge. Use the same pinned image and volume as the parent study, with the original selected weights and a fresh output path. Copy weights.txt and all three prediction files from routing-confirm-v1 into results before replaying live outputs. The generator receives only questions. The scorer verifies both the prediction sequence and saved weight digest.

```bash
p=competition/glimmer_repair/effort/audit/prompt_check/channel/confirm
m=competition.glimmer_repair.effort.audit.prompt_check.channel.confirm
python -m "$m.score" "$p/results" > /tmp/confirmed.json
```

```bash
export PYTHONPATH="$PWD" CELL_SOURCE=/tmp/confirm-source.tar.gz CHECK_QUESTIONS=/tmp/confirm.jsonl
git archive --format=tar.gz HEAD competition/glimmer_repair/muse/predict.py jinja-templates/muse-glimmer competition/glimmer_repair/effort/audit/prompt_check/channel/predict.py "$p/predict.py" > "$CELL_SOURCE"
python -m "$m.design" "$CHECK_QUESTIONS"
modal run --detach "$p/modal_run.py::compare"
```

## Results

The ten-row check repeated its advantage over always using long generation on this panel. The post-training advantage did not repeat. Always going long got 28 of 32 right, with two runnable errors, two unusable answers, four complete pairs and 170,716 generated tokens. Starting with the selected adapter and checking against trusted numbers got 29 right, with two runnable errors, one unusable answer, five pairs and 109,486 tokens. Starting with short original Glimmer and applying the same check also got 29 right and five pairs. It made one runnable error, left two unusable and used only 62,159 tokens. Both exact routes passed the comparison with always going long. Neither execution-only route did.

The one-answer improvement is fragile. The two exact routes did better than random retries on correct answers. The original-first route needed ten retries and the selected-first route needed 21. These are simulated token totals on the same requests. Testing every option cost more. Reusing the same meanings and a trusted numerical example limits the result. There is no evidence here that training is necessary for the savings.

| First | Check | Retries | Correct | Wrong | Unusable | Pairs | Gained | Lost | Tokens | Random correct | Random tokens | Meets rule |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| base | never | 0 | 21 | 10 | 1 | 1 | 0 | 0 | 4871 | 21.0 | 4871.0 | False |
| base | execution | 1 | 22 | 10 | 0 | 2 | 1 | 0 | 9637 | 21.21875 | 10205.875 | False |
| base | exact | 10 | 29 | 1 | 2 | 5 | 8 | 0 | 62159 | 23.1875 | 58219.75 | True |
| selected | never | 0 | 10 | 8 | 14 | 1 | 0 | 0 | 2092 | 10.0 | 2092.0 | False |
| selected | execution | 14 | 23 | 8 | 1 | 3 | 13 | 0 | 71435 | 17.875 | 76780.25 | False |
| selected | exact | 21 | 29 | 2 | 1 | 5 | 19 | 0 | 109486 | 21.8125 | 114124.375 | True |

The design and routing rule were frozen at b4f1200a. The scorer was implemented while inference ran. The report records the ten-row decision and every scoring outcome. A dot means match, x means mismatch and e means execution failure. To inspect the choices interactively, generate the offline explorer below. It also shows an execution-only check on the single alternative log for the earlier panel. The original earlier protocol used both logs for its execution-only comparison.

```bash
python -m competition.glimmer_repair.effort.audit.prompt_check.channel.confirm.demo /tmp/fallback.html
```

## How much does the example matter?

After scoring, we held all predictions fixed and repeated the check with each of the 128 candidate ten-row examples, then with every unordered pair of distinct examples. A mismatch on either triggers the long answer. The previously chosen example stays fixed for the prospective result above. We did not choose a replacement.

| Start short with | Examples checked | Choices meeting all targets | Correct out of 32, range | Generated tokens, range |
| --- | ---: | ---: | ---: | ---: |
| Original | 1 | 52 / 128 | 24–30 | 33,900–66,180 |
| Selected | 1 | 31 / 128 | 25–30 | 80,493–113,344 |
| Original | 2 | 6,208 / 8,128 | 24–30 | 33,900–66,180 |
| Selected | 2 | 3,997 / 8,128 | 25–30 | 80,493–113,344 |

The token savings survived every choice. Accuracy depended on which mistakes the example exposed. Two examples met the original rule more often, at the expense of a second trusted answer. These overlapping choices reuse exactly the same requests. They give no estimate of uncertainty on new human questions.

One accepted short query returned NULL when tests passed but no issue merged. The correct rate is zero. The [demonstration](boundary.py) runs both saved queries on three small histories constructed after inspection. The [full record](results/sensitivity.json) gives every example decision in seed order from 0 to 127 and all marginal distributions. Combine its checks with the original report and prediction files to reconstruct any choice. The scorer replays the original fixed choice as a consistency check.

```bash
m=competition.glimmer_repair.effort.audit.prompt_check.channel.confirm
p=competition/glimmer_repair/effort/audit/prompt_check/channel/confirm
python -m "$m.sensitivity" "$p/results" > /tmp/sensitivity.json
cmp /tmp/sensitivity.json "$p/results/sensitivity.json"
python -m "$m.boundary" /tmp/zero-or-missing.html
```
