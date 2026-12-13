# Classify evidence before the analyst picks a question

## Protocol fixed before inference

The [eight-workflow pilot](../results/hidden/tables.md) suggested that withholding the requested goal helped original Glimmer. This experiment tests whether Halo training adds anything under that same condition. Every model sees both candidate event names and one field description. Neither training for the new adapters nor evaluation reveals which event the analyst will ask about. Code uses each classification for both goals and checks which IDs lack a verdict. Glimmer never sees the roster.

We compare original Glimmer with three training conditions. All models receive identical four-example inference prompts and choose the highest scoring single letter among A, B, C and D. They mean first only, second only, both and neither. Ties go to the earliest letter.

* **Hidden** removes just the requested goal from the previous training examples. Each of 72 distinct examples occurs twice because the original two questions now look identical.
* **Reversed** uses the second copy to swap candidate order and remap the answer. This separately tests sensitivity to label position.
* **Visible during training** replays all three earlier event adapters with the goal hidden at inference. The runner verifies their weight hashes. This comparison uses saved weights from the prior job.

Both new methods use the previous pinned Halo Glimmer LoRA recipe, 144 answers, eight updates and seeds 41, 42 and 43. Report every seed. The original runs once with deterministic decoding. The same four training examples demonstrate the format to every model.

## Fresh quiz and decision rule

We wrote 48 synthetic coding workflows with new event pairs and field descriptions. The log layouts, interface and roster generator are shared with earlier work. No test workflow supplies practice examples. Four fields per workflow appear in both candidate orders. These 384 prompts represent 48 related sets of judgments. Each classification serves both goals. The two orders are repeated measurements.

The primary score counts workflows where every field is classified correctly in both orders. Also report workflows with all four completeness decisions correct, false claims of completeness among 96 incomplete reports, false missing among 96 complete reports, label accuracy out of 384 and order disagreements among 192 fields after mapping labels back. Use paired workflow wins and losses against original Glimmer. Bootstrap whole workflows together across seeds for descriptive uncertainty. These are designed examples, so the intervals do not estimate production performance.

Evaluate each new method separately. Advance to independent confirmation only if at least two seeds beat original Glimmer on exact workflows, the mean exact score increases, mean coverage decisions do not decline and mean false completeness falls. The hidden method is primary. Reversed is a separate intervention. Keep the existing SQL candidate unchanged.

## Reproduction

Use the pinned checkout and image in the [coding workflow instructions](../../../../README.md). Run from the checkout root. Training requires one H200 and the three saved event adapters from the [previous run](../README.md) in /tmp/event-results. The previous training command regenerates them if necessary. Fresh weights may differ. Scoring only needs Python 3.12.

```bash
m=competition.glimmer_repair.effort.choices.coverage.events.independent
python -m "$m.build" /tmp/independent-input
bash competition/glimmer_repair/effort/choices/coverage/events/independent/run.sh /tmp/independent-input /tmp/independent-results /tmp/event-results
python -m "$m.score" /tmp/independent-results
python -m unittest "$m.test_independent"
```

## Results and CPU replay

Read the [findings](results/README.md) and [full comparison](results/tables.md). The audit regenerates input digests, checks training records, verifies roster decisions independently in SQLite and reproduces the paired analysis. The viewer works offline.

```bash
r=competition/glimmer_repair/effort/choices/coverage/events/independent/results
python -m "$m.score" "$r" | diff - "$r/scores.json"
python -m "$m.audit" "$r" | diff - "$r/tables.md"
python -m "$m.view" "$r" /tmp/independent.html
```
