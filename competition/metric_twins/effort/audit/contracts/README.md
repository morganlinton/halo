# Does naming the denominator before writing SQL help?

The previous adapter often rounded unrequested values and sometimes pooled trials when each task deserved equal weight. This diagnostic tests a change to the supervised target. The original contest selection stays fixed. No reserved prompts enter this study.

## Protocol frozen before prediction

Each arm mixes all 192 original practice rows with 192 new rows in identical order. Direct writes SQL. Neutral inserts a generic formatting reminder inside SELECT. Contract inserts a short comment naming the operation, eligibility or weighting rule there instead. Removing the comment yields identical targets. Neutral controls for generating extra text. Its full training token count must be within 2% of Contract. We measure token counts in the image. All arms use the same pinned Halo Glimmer recipe, one epoch and seeds 41, 42 and 43. Inference is greedy with a 256-token cap, identical batches and no supplied plan. Base and the earlier selected adapter run once on the same prompts.

The new quiz has four unseen table vocabularies and question phrasings. The layouts use successes, individual attempts, failures or a join. Six distinctions recur from training by design. Two more require new combinations involving eligibility or three draws. This measures transfer within a family of metrics. It is synthetic and shares mathematical operations with practice. Each query must return both agent values on all 18 histories. The Python reference enumerates draws and must match SQLite. Allow absolute or relative error of 1e-8, ignore row order and reject missing or duplicate agents.

Primary outcome is complete pairs out of 32. Compare Contract against Neutral within seed. Call the supervision promising only if it wins at least two seeds and has positive mean difference against both Neutral and Direct. Report all seeds and both subsets. Compare with base and selected separately. Report the original 16 development pairs as a regression check. A mean below selected is a regression. Historical METR questions are an already inspected diagnostic. Report unusable outputs alongside reversals. Never select a replacement on these results. No independent significance claim across reused questions.

## Private reproduction

Use the private volume containing the previously selected adapter in selected. Set CELL_VOLUME to a fresh volume with that adapter for a rerun. The job refuses to overwrite an existing seed. These commands incur GPU charges.

```bash
export PYTHONPATH="$PWD" CELL_SOURCE=/tmp/contracts.tar.gz
git archive --format=tar.gz HEAD competition/metric_twins examples/sft/muse_glimmer halo jinja-templates/muse-glimmer scripts pyproject.toml > "$CELL_SOURCE"
for seed in 41 42 43; do
  modal run --detach competition/metric_twins/effort/audit/contracts/modal_run.py::compare --seed "$seed"
done
```

## CPU replay

Use the [pinned METR download](../../decisions/CONTEXT.md). The archive includes prompts, predictions, training configs, trainer states and weight hashes. The [retry study](../retry_lab/README.md) reuses the aggregation quiz as a regression check.

```bash
d=competition/metric_twins/effort/audit/contracts
python -m competition.metric_twins.effort.audit.contracts.score "$d/results" /tmp/metr-runs.jsonl > /tmp/contracts.json
cmp /tmp/contracts.json "$d/results/report.json"
```
