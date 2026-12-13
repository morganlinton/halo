# Which mistakes disappear on small logs?

We designed this extra CPU audit while the inference job was running. Keep all original scores and the primary comparisons unchanged. Run every new SQL prediction on all nonempty multisets of up to six issue histories drawn from two settings and seven outcomes. This gives 38,759 patterns per layout. Include an unrelated repository, share issue identifiers across settings and vary insertion order, prices and whether settings share model or effort. Setting names, bills, permutations, larger groups and additional repositories are sampled or fixed. Only the outcome multisets are exhaustive.

Check Python arithmetic against reference SQL for every history. For each request report matches, execution errors and wrong results by issue count. Save the first failure. Measure how often a wrong query appears right, whether the larger audit exposes additional errors and whether the two ten-row checks detect those errors. Keep known scoring failures even if they match every small log. Count each request once in summaries. Pattern frequencies describe this enumeration only.

Run locally with a fresh scratch directory outside the repository. This can take hours. To resume use the same code and inputs with the same scratch directory. Never rely on someone else's cache.

After observing the prompt comparison we added an identical replay of its explicit SQL answers. This is a second analysis of the same patterns. Both commands preserve the original quiz scores.

```bash
m=competition.glimmer_repair.effort.audit
p=competition/glimmer_repair/effort/audit
python -m "$m.log_sweep.six.fresh.depth" "$p/log_sweep/six/fresh/results" /tmp/depth-first > /tmp/depth-first.json
python -m "$m.prompt_check.depth" "$p/prompt_check/results" /tmp/depth-explicit > /tmp/depth-explicit.json
```

## Results

Across both layouts the first wording required 4,689,839 distinct candidate executions and the explicit wording required 4,418,526. Identical requests for the same metric and SQL share work. The tables count each requested prediction, so repeated outputs contribute repeatedly. Every scoring pass survived and every earlier failure failed somewhere. The original four passing answers and the 70 explicit-prompt passes are still the same requests.

The two tiny columns count failed requests also caught by each ten-row design, including execution errors. The alternative caught every changed error under both wordings. On familiar meanings with explicit wording it missed three runnable errors. This is retrospective evidence for specific contracts. The two full reports preserve the first failing history index, actual result and expected result for each failure. Regenerate the history with depth.history(index).

### First wording

| Model | Meanings | Prior grade | Requests | All small logs pass | Original tiny catches | Alternative catches | Matching executions | Wrong executions | Execution errors |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| base | Familiar | invalid | 4 | 0 | 4 | 4 | 0 | 0 | 155036 |
| base | Familiar | wrong | 28 | 0 | 28 | 28 | 0 | 1085252 | 0 |
| base | Changed | invalid | 2 | 0 | 2 | 2 | 0 | 0 | 77518 |
| base | Changed | wrong | 30 | 0 | 30 | 30 | 0 | 1162770 | 0 |
| selected | Familiar | correct | 3 | 3 | 0 | 0 | 116277 | 0 | 0 |
| selected | Familiar | wrong | 29 | 0 | 29 | 29 | 0 | 1124011 | 0 |
| selected | Changed | correct | 1 | 1 | 0 | 0 | 38759 | 0 | 0 |
| selected | Changed | invalid | 1 | 0 | 1 | 1 | 0 | 0 | 38759 |
| selected | Changed | wrong | 30 | 0 | 28 | 30 | 6324 | 1156446 | 0 |

### Explicit wording

| Model | Meanings | Prior grade | Requests | All small logs pass | Original tiny catches | Alternative catches | Matching executions | Wrong executions | Execution errors |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| base | Familiar | correct | 20 | 20 | 0 | 0 | 775180 | 0 | 0 |
| base | Familiar | invalid | 4 | 0 | 4 | 4 | 0 | 0 | 155036 |
| base | Familiar | wrong | 8 | 0 | 8 | 5 | 120632 | 189440 | 0 |
| base | Changed | correct | 11 | 11 | 0 | 0 | 426349 | 0 | 0 |
| base | Changed | invalid | 12 | 0 | 12 | 12 | 0 | 0 | 465108 |
| base | Changed | wrong | 9 | 0 | 4 | 9 | 129825 | 219006 | 0 |
| selected | Familiar | correct | 26 | 26 | 0 | 0 | 1007734 | 0 | 0 |
| selected | Familiar | invalid | 4 | 0 | 4 | 4 | 0 | 0 | 155036 |
| selected | Familiar | wrong | 2 | 0 | 2 | 2 | 18590 | 58928 | 0 |
| selected | Changed | correct | 13 | 13 | 0 | 0 | 503867 | 0 | 0 |
| selected | Changed | invalid | 9 | 0 | 9 | 9 | 0 | 0 | 348831 |
| selected | Changed | wrong | 10 | 0 | 7 | 10 | 56813 | 330777 | 0 |
