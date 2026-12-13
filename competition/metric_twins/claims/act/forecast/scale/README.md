# When should a coding agent say “done”?

I trained Meta Muse Glimmer 30B with Halo to predict what a Python function should do before editing it. This branch contains the training and scoring code, a pinned recipe and small offline tests. The original requests and trained adapters are outside this code release. These tests exercise the method without reproducing the measured model scores.

From the repository root with Python 3.12, PyYAML and pytest, run

```sh
python -B -m pytest -q --import-mode=importlib competition/metric_twins
```

[world.py](world.py) defines a restricted repair task. A short check can pass even if a wrapper still changes the wrong string. [The grader](../witness.py) looks for an input that distinguishes the repair from the requested behavior. [The training script](run.py) uses [demonstrations](teacher.py) and [the Halo recipe](selected.yaml). [retry_review.py](retry_review.py) separates the guided review and scripted retry from the trained reviewer vote. [verifier.py](verifier.py) evaluates a second opinion with the writer held fixed.

The unit tests cover all twelve operation families on new fixtures. The scope fixture supports a separate regression test. None of the test fixtures are measured model predictions.
