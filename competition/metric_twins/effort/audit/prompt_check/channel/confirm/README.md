# Prospective repeat of the ten-row fallback rule

The [first replay](../ROUTING.md) identified a promising rule on reused answers. Freeze it here. Ask the selected ordinary SQL adapter first. Run its answer on the previously selected alternative ten-row log. Keep a match. Otherwise use a fresh long answer from original Glimmer, even if that answer fails. The check needs trusted expected results on one example for each metric. It sees no scoring history. No choice depends on any long answer.

Use precisely the same ten attempts and the same eight changed meanings. Hold out two new physical layouts, two new phrasings per meaning and 128 new scoring histories per layout. The layouts share structure with earlier ones. Each answer must pass all histories. Each complete pair requires both meanings in both phrasings on one layout. The 32 requests share four distinctions. This tests repeatability under a limited shift. It is not an independent human evaluation or a new set of concepts.

Generate short direct answers with a 1,024-token cap for both original and selected. Generate the long fallback independently for every request using original Glimmer, free recipient choice and an 8,192-token cap. Use the same seed, questions, greedy decoding, batch size, model revision, chat template and adapter as before. Count all generated tokens from the short run plus the long runs a route uses, including incomplete outputs. This simulates a deployment. The experiment itself pays for every comparison.

Compare selected first with long alone by the original rule. Require fewer generated tokens, at least as many correct individual answers and complete pairs, no more runnable errors and more correct answers than expected under uniformly random retries of equal count. Report gains, losses, invalid outputs and every retry. Compare original first with the same exact check. Claim that training adds value to routing only if selected first also matches or exceeds that control on both accuracy measures with no more runnable errors or generated tokens, improving at least one. Repeat the comparison with an execution-only check to show the value of the trusted numbers. Report every outcome. No further tuning on these items.

The alternative log is panels()[0][77] in the earlier fresh design. Generate scoring histories with sample(i, False) for i from 50000 through 50127. Use independent Python arithmetic and check it with reference SQL. No answer keys enter generation.

## Reproduce

The first command block replays archived predictions locally. The second incurs a Modal H200 charge. Use the same pinned image and volume as the parent study, with the original selected weights and a fresh output path. Copy weights.txt and all three prediction files from routing-confirm-v1 into results before replaying live outputs. The generator receives only questions. The scorer verifies both the prediction sequence and saved weight digest.

```bash
p=competition/metric_twins/effort/audit/prompt_check/channel/confirm
m=competition.metric_twins.effort.audit.prompt_check.channel.confirm
python -m "$m.score" "$p/results" > /tmp/confirmed.json
```

```bash
export PYTHONPATH="$PWD" CELL_SOURCE=/tmp/confirm-source.tar.gz CHECK_QUESTIONS=/tmp/confirm.jsonl
git archive --format=tar.gz HEAD competition/metric_twins/muse/predict.py jinja-templates/muse-glimmer competition/metric_twins/effort/audit/prompt_check/channel/predict.py "$p/predict.py" > "$CELL_SOURCE"
python -m "$m.design" "$CHECK_QUESTIONS"
modal run --detach "$p/modal_run.py::compare"
```
