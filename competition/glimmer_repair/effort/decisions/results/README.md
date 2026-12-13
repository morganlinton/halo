# Repeated-execution transfer results

The [plan](../PLAN.md) fixed the questions, scoring rule and comparison before inference. Each robust point requires both questions under both phrasings on four logs. The pair column scores each phrasing separately. The matched-layout columns are exploratory. They count the same twelve individual questions across two representations of identical records.

| Analyst | Robust /6 | Pairs /12 | Singles /24 | Runnable errors | Both layouts | Wide only | Long only | Neither | Wrong but matches twin /24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base | 2 | 5 | 13 | 6 | 3 | 7 | 0 | 2 | 0 |
| vanilla-41 | 3 | 7 | 19 | 3 | 7 | 4 | 1 | 0 | 1 |
| paired-41 | 2 | 6 | 16 | 7 | 5 | 5 | 1 | 1 | 2 |
| shuffled-41 | 1 | 5 | 14 | 10 | 4 | 5 | 1 | 2 | 1 |
| vanilla-42 | 0 | 1 | 6 | 8 | 2 | 0 | 2 | 8 | 0 |
| paired-42 | 2 | 6 | 15 | 9 | 5 | 4 | 1 | 2 | 2 |
| shuffled-42 | 2 | 6 | 15 | 8 | 5 | 5 | 0 | 2 | 0 |
| vanilla-43 | 3 | 7 | 17 | 7 | 5 | 6 | 1 | 0 | 2 |
| paired-43 | 2 | 6 | 16 | 7 | 6 | 4 | 0 | 2 | 2 |
| shuffled-43 | 3 | 7 | 18 | 6 | 6 | 5 | 1 | 0 | 2 |

Vanilla means ordinary training. Paired means semantic twins. Shuffled means two different metrics from the same project in one conversation. Each number after a name is a training seed. The base is unmodified Glimmer.

## Which combinations passed?

| Analyst | wide-repeatability | long-unit | wide-unit | long-repeatability | wide-conditional | long-conditional |
|---|---|---|---|---|---|---|
| base | no | no | yes | no | yes | no |
| vanilla-41 | no | yes | yes | no | yes | no |
| paired-41 | no | yes | yes | no | no | no |
| shuffled-41 | no | yes | no | no | no | no |
| vanilla-42 | no | no | no | no | no | no |
| paired-42 | no | yes | yes | no | no | no |
| shuffled-42 | no | yes | yes | no | no | no |
| vanilla-43 | no | yes | yes | no | yes | no |
| paired-43 | no | yes | yes | no | no | no |
| shuffled-43 | no | yes | yes | no | yes | no |

The [job](job.json) used one H200 and code from revision 194b7a77. Only training inputs and inference prompts went to the GPU alongside the pinned source and model files. The local scorer regenerated the fixtures. The [full report](scores.json) includes misses and failure types. The [diagnostic](diagnostic.json) records cross-layout agreement and questions whose wrong SQL reproduced the other twin’s answer on every fixture. These diagnostics were chosen after the experiment began.

Rebuild from the checkout root. The HTML includes archived model outputs for the mirrored logs.

```bash
m=competition.glimmer_repair.effort.decisions
d=competition/glimmer_repair/effort/decisions/results
python -m "$m.compare" "$d" > /tmp/scores.json
diff "$d/scores.json" /tmp/scores.json
python -m "$m.diagnose" "$d" /tmp/decisions.html > /tmp/diagnostic.json
diff "$d/diagnostic.json" /tmp/diagnostic.json
```

## What we learned

Twins minus shuffled scored +1, 0 and −1 across the three seeds. The mean difference was zero. Every training method averaged two of six, equal to original Glimmer. Twins consistently passed both unit combinations and missed the other four. No analyst passed the full repeatability comparison in either layout. Individual answers sometimes succeeded. Stable scores can hide stable errors.

These six combinations share concepts. The repeated seeds measure training variation. This small test cannot establish equivalence. The layout breakdown and matching-twin diagnostic are exploratory. The control changes the ordering of second answers, and the original adapters came from a separate job. The [job record](job.json) identifies the new run. The original candidate remains fixed.
