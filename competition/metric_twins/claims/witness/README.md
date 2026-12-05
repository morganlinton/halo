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

## First result and frozen follow-up

The trained model solved 13/20 direct pairs versus 1/20 for original Glimmer. It reduced false approvals from one to zero, missing the threshold of two fewer. Original free solved all 20. Inspecting errors showed that 25 original direct replies included extra prose. A retrospective reader that takes the last integer, integer, verdict triple raised original direct to 10 pairs and 26 fully correct answers. Trained direct stayed at 13 pairs and 31 answers. Keep the strict results. The last-triple rule can also pick a number from an explanation by mistake.

Freeze the same two readers for a separate 24-patch transfer panel. This changes examples, wording and presentation to diffs. Some reasoning patterns recur. Use the same models, saved weights, token ceiling and both modes. No training on either panel. Primary transfer comparison uses the last-triple reader. Report strict too.

Try an optional two-stage review. Accept a direct CAUGHT only when it contains two different integers. Otherwise use original free, even if that answer is invalid. Apply the identical rule starting with original direct. Count both generations whenever escalating. Claim a useful trained shortcut only if it matches or beats both always using original free and original-first on fully correct answers and complete pairs, has no more false approvals or missed good tests, and uses at least 20% fewer generated tokens than each. No reference values enter this decision. This simulates routing and cannot establish dollar or latency savings. Report every result.

```text
43fce64942116d426cbbbde8a02f93e9d82a105e10d7e5384a8ce31adf131bd0  transfer/questions.jsonl
49b293a39bf6e4566cd059b0fb5d15388d3e802fa85b608ef3463012d661c4ed  transfer/key.jsonl
```
