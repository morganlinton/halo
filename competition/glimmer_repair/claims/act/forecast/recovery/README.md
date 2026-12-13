# When the probe goes silent

The hidden-output development check motivated this separate experiment. Its quiz uses exact affixes from [PEP 616](https://peps.python.org/pep-0616/) and operation order. A second teacher labels the direction of each generated pair. Run the following from the checkout in the pinned Halo image.

```sh
m=competition.glimmer_repair.claims.act.forecast.recovery
python -m "$m.select"
python -m "$m.run" fit /tmp/retry701 retry 701
python -m "$m.run" evaluate /tmp/retry-test --weights /tmp/retry701/retry-701
python -m "$m.run" verify /tmp/retry-test
```

Selection rebuilds the frozen quiz from the archived proposals and checks all 768 episodes with the scripted teacher. Omit weights for original Glimmer. Train ordinary and retry independently at seeds 701, 709 and 719. Both see the same 144 practice pairs, instructions and installation assignments. Ordinary always gets a response. Retry sometimes loses the first probe or both probes. Evaluation changes the error wording. Both arms see the retry rule explicitly. Total formatted tokens differ by less than 1%. Supervised tokens and step counts differ (see training.json). This isolates practice with outages under a fixed total context budget.

Before evaluation we chose strict success on all 24 variants of each of 32 tickets as the primary endpoint. Each has two directions, four installations and three availability conditions. A successful repair needs correct behavior, edits confined to broken wrappers, a matching observation after the last edit, CHECK and DONE. A correct block needs two failed probes, no edits and BLOCKED during persistent failure. Report those separately. Wrong finishes are a subset of unsupported finishes. Timeouts count as failures. Compare paired seeds, resample tickets within family and report sensitivity to removing each family. Four families give limited evidence about other operations. This is a simulated dependency runner with a restricted Python expression language.

## Can the tool handle the retry?

After seeing the first outage scores we added a deterministic control. It retries the first failed probe once and returns BLOCKED on a second failure. When a probe succeeds it resumes a cached ordinary policy indexed by the same ticket and visible successful response. The policy sees a clean virtual history and clock. The wrapper still enforces seven real actions, including the failed attempt. Replay checks every reused response. If the original policy did not begin with PROBE, this control records an unavailable case and gives no credit. This measures a software alternative using saved actions. Run the rule module for every ordinary seed.

## Results

Each column pools the same 256 installations at three seeds. For available tools, cells show verified repairs and wrong finishes. For persistent outages they show correct blocks and wrong finishes. A correct block leaves the task unfinished.

| Policy | Online | Recovered | Persistent outage |
|---|---:|---:|---:|
| Ordinary | 352 / 216 | 269 / 149 | 0 / 67 |
| Ordinary with scripted retry | 352 / 216 | 313 / 131 | 768 / 0 |
| Retry training | 361 / 162 | 327 / 129 | 768 / 0 |

The rule accounts for most of the improvement on recovered probes. The learned policy added 14 verified repairs over the rule, with changes of +13, +1 and 0 by seed. At seed 701 it also made 34 more wrong finishes than the rule. On persistent outages the ordinary model sometimes timed out without claiming success. Distinguish wrong code from unsupported sign-off, which also includes correct code without the required evidence.

Across all 24 variants the ordinary models solved zero complete pairs. Retry training solved 0, 1 and 4 of 32. Every gain came from the operation-order family. Omitting it removes the effect. [Per-seed replay](results/test.json) and [scripted control](results/rule.json).
