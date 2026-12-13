# Can Glimmer invent the test that shows a CI policy is wrong?

A developer supplies a short Python function and a policy in English. The starter passes every single-event check. Glimmer chooses a multi-event history, predicts the required Boolean, observes what the function actually returns and decides whether to patch it. The runner reveals only the current function's output. Every decision, including DONE, belongs to the model.

For example, paging after any recent failure and paging only after the latest failure agree on every single event. A failed build followed by a success can separate the policies. The model gets no worked output or proposed history.

## Frozen comparison

Use original Muse Glimmer 30B and three paired Halo LoRA seeds (307, 349, 401). Both training arms use the same tickets, starting code, edits, final tests and order. Ordinary starts with a test on which both interpretations agree. Distinguish starts with a test on which they differ. This also changes the subsequent feedback and history. Each fit has 180 decisions, 47,462 formatted tokens and ten updates. Alternate training order. All arms use the same prompt, greedy decoding, 48 tokens per action and at most seven actions. Save every run.

The fresh quiz has eight held-out policy pairs. Cross both requests with both starting implementations. Sixteen starts need repair and sixteen already work. Score final behavior against independent Python predicates on every history of lengths one through five plus longer cases. The runner interprets a bounded subset of Python. This is a finite test, with no claim of equivalence on all histories.

Primary outcome is recovery on the sixteen broken starts. Before editing, the agent must predict the correct answer on an input that exposes the bug. It must then repair the function, correctly predict and observe an output on the final version, pass CHECK and say DONE. Require a gain in two or more seeds and in aggregate, with no pooled increase in false stops and no decline in verified finishes or preserved working starts. Record every point even if this fails.

Also score both requests on the same starter, complete four-way groups, behavior after rotating status letters, and the same quiz with the policy hidden. Hidden opposite requests have identical prompts, singleton checks and tool behavior for identical actions. Treat renamed and hidden conditions as controls. Count repeated seeds as correlated. Keep this quiz separate from the earlier string repair study.

From the checkout in the pinned Halo image on one H200, run the following commands. The verification command also works on CPU with saved traces. The final argument may point at a downloaded results directory.

```sh
m=competition.glimmer_repair.claims.act.forecast.ci.run
python -m "$m" run /tmp/ci-study
python -m "$m" verify /tmp/ci-study
```
