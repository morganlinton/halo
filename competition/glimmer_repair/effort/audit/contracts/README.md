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
git archive --format=tar.gz HEAD competition/glimmer_repair examples/sft/muse_glimmer halo jinja-templates/muse-glimmer scripts pyproject.toml > "$CELL_SOURCE"
for seed in 41 42 43; do
  modal run --detach competition/glimmer_repair/effort/audit/contracts/modal_run.py::compare --seed "$seed"
done
```

## CPU replay

Use the [pinned METR download](../../decisions/CONTEXT.md). The archive includes prompts, predictions, training configs, trainer states and weight hashes. The [retry study](../retry_lab/README.md) reuses the aggregation quiz as a regression check.

```bash
d=competition/glimmer_repair/effort/audit/contracts
python -m competition.glimmer_repair.effort.audit.contracts.score "$d/results" /tmp/metr-runs.jsonl > /tmp/contracts.json
cmp /tmp/contracts.json "$d/results/report.json"
```

## Results

We froze the lessons at aa0091c1. Three private Modal H200 jobs trained nine Halo adapters. Direct used 104,248 tokens. Neutral used 106,552 and Contract used 106,300. The fresh quiz contains eight question pairs per layout with wording shared across layouts. The historical counts reuse 12 answers across overlapping comparisons. Every model saw the same prompts.

| Model | Pairs /32 | Familiar /24 | New /8 | Single /64 | Dev /16 | METR correct /2280 | Reversed | Unusable |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| base | 3 | 2 | 1 | 15 | 4 | 1710 | 295 | 0 |
| selected | 0 | 0 | 0 | 0 | 14 | 190 | 44 | 760 |
| direct-41 | 18 | 18 | 0 | 41 | 15 | 2090 | 0 | 190 |
| neutral-41 | 15 | 15 | 0 | 40 | 13 | 190 | 0 | 2090 |
| contract-41 | 17 | 15 | 2 | 43 | 16 | 1710 | 4 | 380 |
| direct-42 | 17 | 17 | 0 | 45 | 12 | 570 | 0 | 1710 |
| neutral-42 | 8 | 6 | 2 | 29 | 6 | 190 | 0 | 1900 |
| contract-42 | 17 | 16 | 1 | 40 | 11 | 0 | 0 | 2280 |
| direct-43 | 14 | 14 | 0 | 37 | 7 | 950 | 52 | 1140 |
| neutral-43 | 4 | 2 | 2 | 30 | 6 | 1140 | 46 | 760 |
| contract-43 | 17 | 17 | 0 | 44 | 9 | 380 | 16 | 1864 |

Contract solved 17 of 32 pairs in every run. Only nine of those pairs were common to all three. It beat the generic note by 2, 9 and 13 pairs. Against plain SQL the differences were −1, 0 and +3. This meets the modest rule we set in advance. The advantage over ordinary training is small. Original Glimmer solved three pairs and the earlier selected adapter solved none on this quiz.

All three training conditions fell below the selected adapter on average on the earlier development quiz. On the separate historical replay, Direct 41 returned both numbers correctly in 2,090 of 2,280 executions. Contract 42 produced no usable answers. In one query it read a column called w from a table that only supplied wins. The model had learned to write w as a temporary name during training. That observation motivated a separate test of column naming.

## Zero wins demonstration

```bash
python -m competition.glimmer_repair.effort.audit.contracts.demo competition/glimmer_repair/effort/audit/contracts/results /tmp/zero-wins.html
```

The script chooses the first question with a numerical base error from the sorted pairs all three Contract runs solved and base missed. It executes the archived predictions again on fixture 0-0 and three variations. The example illustrates a success. It does not estimate average improvement.
