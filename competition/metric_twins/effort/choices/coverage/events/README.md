# What does the record prove?

## Before inference

A routing request can name an expensive model even when a cheaper one handles the task. Can Glimmer distinguish the requested model from the one that served the run?

Both methods see the same two candidate events, requested goal and field description. Ordinary Halo SFT answers whether the field counts. Event training labels what the field measures as first only, second only, both or neither. Code maps that label to the requested goal. Both methods use the same roster calculation. It unions the IDs of accepted fields and checks who is missing. Glimmer never sees IDs or gold flags. This is classification with supplied event names. It does not test free text extraction from raw logs.

Train 144 examples in the same order per seed using the pinned Glimmer recipe, eight updates and seeds 41–43. Run original Glimmer and every adapter with both prompts, four corresponding practice demonstrations and one constrained token. Choose the highest raw score among A through D (first letter wins ties) or Y versus N (ties mean no). As a control, fit a separate direct threshold per model on four development workflows. Minimize field errors, then prefer the threshold closest to zero, then the larger one. Never fit on the twelve fresh test workflows.

Each workflow has two goals, four fields and two presentations that reverse the candidate order and change wording. The primary score requires all sixteen eligibility decisions. Also count individual field accuracy, exact event labels, correct roster decisions throughout a workflow, and false complete and false missing reports. Each error has 24 opportunities. These synthetic workflows share generation rules. Some fields cover both goals or neither.

Compare event training with original Glimmer using the same event prompt, and with direct training under both thresholds. Advance only if mean exact workflows improve over all three controls, at least two seeds beat each control and total false completeness falls against each (repeat the single original count three times for comparison). Report every run even when the strict score ties at zero. Keep the contest candidate unchanged pending independent confirmation.

## Reproduce

Use Python 3.12 and a fresh directory. Training requires one H200 in the pinned Halo image. The archive records the image digest. Scoring runs on CPU.

```bash
m=competition.metric_twins.effort.choices.coverage.events
python -m "$m.build" /tmp/events
bash competition/metric_twins/effort/choices/coverage/events/run.sh /tmp/events /tmp/event-results
python -m "$m.score" /tmp/event-results
python -m unittest "$m.test_events"
```
