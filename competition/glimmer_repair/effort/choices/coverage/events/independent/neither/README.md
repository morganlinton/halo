# Can Glimmer reject evidence that proves neither event?

## Protocol fixed before inference

The previous order practice models often treated availability as proof of use. We test extra examples where neither candidate event follows from the record. All models see the two candidate names and one field description. We withhold the analyst's requested goal and all IDs. Code applies each label to both questions and checks the roster.

Both new arms start from original Glimmer, use the same Halo LoRA recipe and take 16 updates on 288 answers. Both include the previous 144 order practice examples. Each adds 72 new descriptions in both candidate orders. The balanced arm adds equal numbers of all four labels. The neither arm keeps the same 18 neutral descriptions and replaces the other 54 with related but insufficient evidence such as permission, forecasts and plans. Thus training changes both the label frequency and the examples. It cannot isolate those effects. Neither rises from 72 to 180 answers out of 288.

Use seeds 41, 42 and 43. Score original Glimmer once, the three saved order practice adapters and all six new adapters. Give every model the same four practice demonstrations, prompt and single-token choice among A, B, C and D. The earlier adapters had half as many training updates. Compare the new methods directly to control for that difference.

## Fresh quiz

The 48 fictional workflows share the earlier interface but use new event pairs and field descriptions. Each has a field for each event, one for both and one for neither. The model judges each separately in both orders. The 384 labels are repeated measurements on 48 workflows. The irrelevant field covers every ID, the last four or the first four in equal numbers of workflows. Its coverage varies independently of the intended completeness decision. There are 96 complete and 96 incomplete reports across goals and presentations.

The primary comparison is false complete reports for extra neither practice versus balanced training. Track false missing separately to detect blanket rejection. Count correct rejections among 96 irrelevant presentations, useful fields rejected among 288, exact workflows with all eight labels correct, and workflows with all four coverage decisions correct. Compare each seed and report all runs. Bootstrap whole workflows together across seeds for descriptive paired differences.

Call the intervention promising only if false completeness drops in at least two matched seeds and on average, mean exact and coverage scores do not fall, and total wrong coverage decisions decrease. Require the same checks against original Glimmer before advancing. Keep the existing contest entry until independent confirmation. This is a synthetic classification task. It supplies event definitions and does not establish performance on arbitrary logs.

## Reproduce

Use the pinned Halo checkout and image from the [coding workflow instructions](../../../../../README.md). Run from the checkout root on one H200. Supply the previous order practice checkpoints from the [independent comparison](../README.md). The runner verifies each weight digest. Regenerated adapters can differ. CPU scoring needs Python 3.12.

```bash
m=competition.glimmer_repair.effort.choices.coverage.events.independent.neither
python -m "$m.build" /tmp/neither-input
bash competition/glimmer_repair/effort/choices/coverage/events/independent/neither/run.sh /tmp/neither-input /tmp/neither-results /tmp/independent-results
python -m "$m.score" /tmp/neither-results
python -m unittest "$m.test_neither"
```

## CPU replay

The [findings](results/README.md) link every score. The audit checks input hashes and training records, independently verifies roster decisions in SQLite and computes paired differences. The viewer lets you compare any two saved models on the same records.

```bash
r=competition/glimmer_repair/effort/choices/coverage/events/independent/neither/results
python -m "$m.score" "$r" | diff - "$r/scores.json"
python -m "$m.audit" "$r" | diff - "$r/tables.md"
python -m "$m.view" "$r" /tmp/neither.html
```
