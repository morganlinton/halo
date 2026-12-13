# What can a team check without a numerical answer key?

This supplementary analysis was specified while the new predictions were running, before inspecting them. Keep the original comparisons fixed. Use only SQL that runs on all 128 scoring histories. Test whether changing irrelevant details changes the answer, or changing a unit fails to change the answer as required. A violation is evidence against a query. Passing gives no guarantee.

Start with each of the two fixed ten-row logs. Check the output shape (one row for every observed setting in the requested repository, three columns, numeric or missing value), then make each of these changes separately.

* Reverse insertion order.
* Rename models, effort levels and issue identifiers bijectively. Undo the setting names on output.
* Add a second copy of the target repository under another repository name.
* Copy every target setting under a fresh model name. The new rows should repeat the corresponding values.
* Duplicate every target issue under a new issue name. Counts double. Rates and averages stay unchanged.
* Multiply every bill by three. Costs triple, with an allowance of 0.0002 for independent rounding to four decimals. Other values stay fixed.
* Add an all-failure setting. Existing values must stay fixed. Require the new row but never supply its value.

Report shape alone, each change, their union and execution errors. Compare the resulting flags with the separate scoring outcomes, including flags on scoring passes. Also report exact tiny checks on the same two starting logs together. The invariants need schema knowledge, the requested unit, synthetic input and multiple executions. They need no numerical answer, model call or query parsing. Report both models and both question halves, even if the checks miss most errors. Keep all histories from this inspection outside training.

## Results

Across both starting logs, shape alone caught all 57 runnable errors on familiar meanings and 57 of 60 on changed meanings. The seven changes added zero detections. No check flagged any of the four correct responses or hit an execution error. This is a weak test of arithmetic because so many queries already failed on shape. Per-change counts (absent means zero), outputs and errors are in [the replay](results/invariants.json). If the starting shape fails, a transformed output with valid shape has no comparable baseline and adds no flag.

```bash
p=competition/glimmer_repair/effort/audit/log_sweep/six/fresh
python -m competition.glimmer_repair.effort.audit.log_sweep.six.fresh.invariants "$p/results" > /tmp/invariants.json
```
