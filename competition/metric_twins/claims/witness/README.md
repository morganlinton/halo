# Would the test catch the old bug?

The receipt adapter withheld every approval. This separate experiment asks about a different claim a coding agent can make. A new regression test passes on the patch. Would its assertion have failed on the old implementation?

The earlier verdict-only development check found five false approvals on twelve weak tests in direct mode and none in free mode. Here both models must also give the integer observed by the test before and after the patch. Run the authored Python examples to obtain both values and the actual verdict. Never run model-generated code. The same value on both versions means the test missed the bug. Different values can still satisfy the same assertion.

## Fixed comparison

Train one new seed 41 Halo adapter from original Glimmer on 270 examples from 15 generated families. Each training target gives two observable integers and the verdict. Compare original and trained Glimmer on 20 hand-written patches with two tests each. Practice and quiz share instructions, syntax and elementary operations. No exact prompts overlap. Some concepts recur from development, including Unicode and rounding. These small programs cannot establish a production error rate. There is no matched verdict-only training arm, so a difference cannot isolate the effect of supervising the two integers.

For each model report direct and free generation separately with identical prompts, greedy decoding and 2,048 generated tokens. The primary measure is complete pairs with both values and verdict correct on both tests. Count invalid replies as misses and report caps, false approvals, missed good tests, correct verdicts backed by wrong numbers, and generated tokens. The strict parser accepts exactly three fields. Inspect malformed outputs before interpreting a gain.

Call this promising for quick reviews only if direct mode gains at least four complete pairs, removes at least two false approvals, and adds at most one missed good test. Report the same comparison in free mode. A direct-only gain cannot establish superiority over original Glimmer with room to reason. Keep the original competition candidate fixed. No further tuning on these items.

Frozen SHA-256 digests

```text
b3429047bd01419df030faf67e42897a6987bdbe8165f34fea5b171c749b6914  vanilla.jsonl
41cc7fa7907cc067ed3c02bdecf35400c1937d9f7dbc4a0731b63f08e3713a6e  quiz/questions.jsonl
6cb7ca2fd0dea2110084cb14bd9533b6e0580f67e9c4f299a1fa93c45f1816a3  quiz/key.jsonl
```

## Reproduce

The first commands run locally. The Modal command uses a billed H200. Use a fresh tag on repeats. It stores the base replies as base.jsonl and the adapter replies as answers.jsonl in the private volume under claims-witness. Only practice data and quiz prompts enter the job.

```bash
p=competition/metric_twins/claims
work=$(mktemp -d)
bash "$p/package.sh" "$work/input" witness
export PYTHONPATH="$PWD" CELL_SOURCE="$work/input/source.tar.gz"
export CLAIM_PROMPTS="$work/input/lessons/quiz/questions.jsonl"
modal run --detach "$p/modal_run.py::run" --tag witness --train-seed 41 --include-base
```
