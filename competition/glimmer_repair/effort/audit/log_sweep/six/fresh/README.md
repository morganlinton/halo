# Can ten attempts catch mistakes we have never seen?

The [small log](../README.md) exposed every known runnable mistake in a retrospective comparison. It contains no accepted change in the target repository. A query that always counts zero approvals could pass. Here we freeze two new layouts, wording, scoring logs, controls and a way to choose a second ten-row design before requesting fresh predictions. No training or checkpoint selection uses this study.

## Predictions

Compare original Glimmer and the original selected ordinary seed 41 adapter. Use identical single-turn prompts and greedy generation capped at 256 tokens. Each gets two layouts, two phrasings and eight pairs. Four pairs reuse the original meanings. Four change a condition, charge or denominator. Some components recur across pairs. Score each answer on 128 independent-of-selection synthetic histories. Require all histories for an answer, and all four answers across both phrasings for a complete pair in one layout. Report each half separately. There are only eight distinctions. Project authors wrote all the questions.

## Which smoke test catches errors?

Use the original ten attempts unchanged. Compare with 128 seeded ten-row alternatives. Each includes a second repository. Before predictions, choose one alternative by maximizing the number of distinguishable pairs of answer vectors over the sixteen meanings. Break ties by covering more combinations of metric and result type (missing, zero, nonzero), then more model and effort values and finally earlier generation order. This requires a reference calculation and a list of possible meanings. Neither model sees these examples. The checks do not repair a query.

The primary count is runnable wrong answers caught on the changed meanings across both models. Report denominators, misses, false alarms on scoring passes and execution failures. A smoke failure includes an execution failure. Exclude queries that cannot run on all scoring logs and count them separately. Compare the original design, the selected alternative and the average over alternatives. Count a design improvement only if the selected alternative catches more than both comparisons, adds no false alarms compared with the original and catches at least as many as the original within each model. A scoring pass can still be wrong on a new log. Inspect every conflict. Report all outcomes even if the original result fails to transfer.

For the training comparison require more complete pairs and fewer runnable wrong answers on changed meanings, with no increase in nonexecuting answers. This is a single frozen adapter comparison. It cannot establish a pairing advantage. No claim about model confidence follows from executable SQL alone.

## Reproduce

The model and image pins are those of the original study and the other Modal comparisons. The paid call needs the original selected weights under selected in the same private volume, an unused small-log-prospect-v1 directory and access to the pinned model. For a local replay, use the last command alone. Copy the four files from that volume directory into results when reproducing live. The scorer verifies the recorded adapter digest and prompt sequence. For every history it checks independent Python arithmetic against SQLite. Per-request strings encode the original tiny test, the 128 alternatives and then 128 scoring histories. A dot means match, x means mismatch and e means execution error.

```bash
p=competition/glimmer_repair/effort/audit/log_sweep/six/fresh
export PYTHONPATH="$PWD" CELL_SOURCE=/tmp/small-log.tar.gz
git archive --format=tar.gz HEAD competition/glimmer_repair jinja-templates/muse-glimmer > "$CELL_SOURCE"
modal run --detach "$p/modal_run.py::compare"
python -m competition.glimmer_repair.effort.audit.log_sweep.six.fresh.score "$p/results" > /tmp/small-log-report.json
```

## Results

Neither model solved a complete pair on either half. The selected adapter failed the transfer rule. On changed meanings both models returned 30 runnable wrong answers. The alternative ten-row log caught all 60, versus 58 for the original and 59.8828125 on average for the alternatives. It met the design rule by a narrow margin over the average. No scoring pass was flagged. Only one changed answer passed, so this tells us very little about false alarms.

The output format explains much of this result. Both models often included the repository as a fourth column or omitted a setting. The [checks without numerical labels](INVARIANTS.md) caught 57 of 60 changed errors just by checking output shape. We investigate the wording in a [separate prompt check](../../../prompt_check/README.md). These scores combine formatting, grouping and arithmetic mistakes.

| Model | Meanings | Correct /32 | Runnable wrong | Nonexecuting | Original caught | Alternative caught |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Original | Familiar | 0 | 28 | 4 | 28 | 28 |
| Selected | Familiar | 3 | 29 | 0 | 29 | 29 |
| Original | Changed | 0 | 30 | 2 | 30 | 30 |
| Selected | Changed | 1 | 30 | 1 | 28 | 30 |

The [larger enumeration](DEPTH.md) is a supplementary check.
