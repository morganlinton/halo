# Does Glimmer follow the evidence when the labels change?

This diagnostic follows the direct-answer pilot. It reuses development records. No reserved prompts enter training or inference.

First exchange the evidence under A and B, keeping A first. For each original model or saved direct adapter count unique-winner questions where the selected label flips and where both decisions are correct. Ties and missing evidence are excluded. The test cannot distinguish first-position preference from preference for the literal label A.

Then let Glimmer choose a calculation or request evidence. A fixed Python calculator receives only the selected operation and the displayed records. To score, the action must be the intended one and its result must match. A wrong operation gets no credit even if two computations happen to agree. The score file groups unsupported actions and wrong operations under format because they are passed to the common scorer as empty responses.

Compare untrained Glimmer with two fresh Halo adapters trained to select operations on the same ordinary and contrast histories as before. Keep the recipe, seed, step count and greedy inference fixed. The menu supplies substantial task knowledge and removes arithmetic. Credit any system improvement to the combination. The comparison within the menu measures the additional effect of training. Primary measure is both correct per development pair. Report original development wording and one new paraphrase separately. Both reuse the same data. This is a closed menu with preformatted inputs, one seed and five familiar concepts. Simple keyword rules may work too. It does not measure general tool use.

From the checkout root, use the same pinned image. The second argument to the shell script contains the two saved direct adapters with their checksums.

```bash
m=competition.glimmer_repair.effort.choices
python -m "$m.tools" /tmp/menu
bash competition/glimmer_repair/effort/choices/menu.sh /tmp/menu /tmp/direct-adapters /tmp/menu-results
python -m "$m.tools" /tmp/menu-results --original /tmp/choice-results
```

For an exploratory text-only baseline, run `python -m competition.glimmer_repair.effort.choices.retrieval`. It chooses the nearest training prompt by cosine similarity over word counts weighted by inverse document frequency. It ignores numeric values, single letters and shared instructions. The selected training action goes through the same calculator. This baseline was added after launch, before seeing the calculator predictions. It is sensitive to wording and is only one simple comparison.

See [all results and limitations](menu-results/README.md). The combined wording count and sensitivity analysis are exploratory. The GPU inputs were fixed at 8971bc58. The menu experiment uses new adapters for tool selection. The label swap uses the earlier direct adapters.
