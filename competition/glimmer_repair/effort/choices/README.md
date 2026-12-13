# Which coding agent should we use?

This exploratory pilot gives Glimmer the evidence directly. It isolates decisions and arithmetic from SQL generation. Each synthetic history supports two questions. Changing the goal can reverse the winner, preserve it or require information the log lacks.

## Plan fixed before inference

Score 30 development pairs across repeatability, workload mix, budget feasibility, missing item links and causal attribution. Primary outcome is both decisions correct with both numerical scores on every answerable question in the pair. Also count correct choices alone, reversals, format errors and unsupported numerical answers. A targeted request earns credit only for the right missing evidence. The winner is a point estimate under the stated objective. No inference about statistical significance is requested.

Use original Glimmer with plain and guided prompts. Compare two Halo adapters with that same guided prompt. Ordinary training samples random histories. Contrast training makes half the retry, mix and budget histories reverse the winner. Both arms see both questions separately, 180 examples, seed 41, ten updates and the same recipe. Rendered token counts are 45,208 and 45,456. Different draws and answer distributions limit attribution. This tests example selection. It cannot isolate conversation pairing or establish seed stability.

The development set uses new wording and records. The reserved 50 pairs use different wording, reversed record order and JSON. Only their digest is saved. Both reuse metric families and some evidence templates. A stronger transfer claim needs independent workflows and natural requests. Keep the original SQL candidate fixed. Never select on the reserved set.

## Reproduce

From the checkout root, use the pinned [Glimmer environment](../README.md). Use fresh output directories. The generator only needs Python. The middle command uses one H200 inside the Halo image.

```bash
m=competition.glimmer_repair.effort.choices
python -m "$m.build" /tmp/choices
bash competition/glimmer_repair/effort/choices/run.sh /tmp/choices /tmp/choice-results
python -m "$m.score" /tmp/choices/gold.jsonl /tmp/choice-results/*.jsonl
```

Compare the generator output with frozen.json. Only the four training and prompt files are needed on the GPU. The scorer rejects missing or duplicate IDs. Responses must give the choice and scores in A,B order, or the requested evidence code. Numeric equality permits equivalent decimal formatting. The stricter pair score penalizes arithmetic errors even when the choice is correct.

## Additional prompt check

The first job returned both original-model predictions and then stopped because the uploaded source archive omitted the Halo training script. Guided Glimmer returned T on 59 of 60 items. Before retrying training we added a separate exploratory check. Run `python -m "$m.examples" /tmp/choices` before the GPU command to include it. All three models receive identical answer examples. The original comparison stays fixed. Package the Halo source and training entry point with the recipe, chat template and experiment scripts. The check uses direct answers with greedy decoding. It cannot establish performance with tools or longer reasoning.

See the [direct results](results/README.md) and [calculator study](MENU.md). Rebuild the offline quiz after generating the development files. It contains the actual predictions and requires no sign-in.

```bash
d=competition/glimmer_repair/effort/choices
m=competition.glimmer_repair.effort.choices
python -m "$m.audit" /tmp/choices/gold.jsonl "$d/results"
python -m "$m.demo" /tmp/choices/gold.jsonl "$d/results" "$d/menu-results" /tmp/agent-quiz.html
```
