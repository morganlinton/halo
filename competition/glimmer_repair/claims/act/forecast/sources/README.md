# Does a coding agent check the installed version before signing off?

A Python wrapper passes a public check on two interpreter releases. Its behavior differs on another input. For each request we install each release in turn. We then reverse the requirement and repeat. The four starts share the same public result. Two need a compatibility change and two should stay as they are.

The agent can read a frozen lockfile and release notes, probe the wrapper, install one of two compatibility functions, run the public check and report the installed version. It gets seven actions. The prediction arm first chooses the expected probe outcome. The ordinary arm reads the same documents without making a prediction. Both then train on the same probe, edit, check and sign-off decisions. Each prediction is a choice between two candidate outputs. Patches select an implementation from a menu. This experiment measures version selection and evidence use within those limits.

## What counts

The primary unit is a request pair. All four runs must pass the behavior fixtures, read the pin, probe the final code, pass CHECK and cite the correct installed release. Both working starts must stay untouched. Count a wrong finish whenever DONE leaves incorrect behavior. Count unsupported finishes separately, including wrong citations or missing checks. Report all training seeds. Treat repeated phrasings within an API as correlated and show each API separately.

Six APIs supply practice and six supply the held-out test. All three seeds (607, 613 and 619) use the same split. Compare prediction and ordinary training on every pair. The swap control reverses patch and outcome labels. The blind control withholds the installed version while leaving the probe available. In that control documented success is impossible by definition. Compare functional correctness, unnecessary edits and citation accuracy instead. A probe can reveal which version is installed. A lookup alone cannot establish that the model used its contents.

## Source record

[Linkup queries and page digests](references.json) identify live web results collected December 6. IDs index the short, manually paraphrased version notes in world.py. The direct searches and fetches supplement eight Deep searches in the playground. We used the Python references, release changes and CPython issues to select behaviors. PEP 616, packaging, shlex and recursive path matching were exploratory leads. Live results can change. Training and evaluation read the frozen notes offline. The runner simulates the named releases on a finite domain. The native check compares those fixtures against the current interpreter. Run it on additional interpreters to check more version boundaries.

Nebius teachers proposed paired requests. Separate models classified the meanings in permuted order. Playground rows require one independent match. Direct API rows require agreement from two other model endpoints. Failed or malformed responses contribute no tickets. The selector also filters near-duplicate wording against earlier project text and the larger string-repair study. The scripted teacher must solve every installation. Solvability checks the assigned formal contract. Teacher agreement can still miss an ambiguity in English.

## Reproduction

Run from the entry checkout. The selection step needs Git history. Use the pinned Halo image for training and evaluation. Choose a new output directory. To score original Glimmer omit the weights option. Replace plain with predict for the other arm. Run each arm at every listed seed. Keep test.json and proposals.json outside training mounts.

```sh
m=competition.glimmer_repair.claims.act.forecast.sources
python -m "$m.native"
python -m "$m.select"
python -m "$m.run" prepare /tmp/source-practice
python -m "$m.run" fit /tmp/source-run plain 607
python -m "$m.run" evaluate /tmp/source-score --weights /tmp/source-run/plain-607
python -m "$m.run" verify /tmp/source-score
```

Optional live regeneration costs provider credits. Pass a local credential file path to mine.py or generate.py. The former saves refreshed pages outside the checkout and compares their hashes. For the latter, run generate, first and second in order with the same output directory. Saved provider responses in proposals.json fix the original sample. Its playground batches include the exact prompts. The calls map uses family index, model index and stage as its key. Live responses can differ.

## Frozen counts and the backport check

Selection retained 400 training pairs and 394 test pairs. The teacher solved 1,600 training installations and 1,576 test installations. Both arms use 4,014 decisions and 223 updates. Their formatted token counts are 1,253,585 and 1,257,599. Sign-off requires the exact installed release.

All 57 native checks passed on CPython 3.9.25, 3.10.22, 3.11.17, 3.12.15, 3.13.17 and 3.14.10. The first 3.9.25 run exposed an error in the native comparison. Python backported the separator change to 3.9.2. We now check for the separator parameter. The original fixture uses 3.9.1. The [3.9 documentation](https://docs.python.org/3.9/library/urllib.parse.html#urllib.parse.parse_qsl) explains the boundary. Historical pins outside those six interpreters rely on the documented rules.

A separate diagnostic uses a familiar API. Python 3.9.2 and 3.10.0 behave identically on the query fixtures. Only the lockfile distinguishes their release numbers. Compare correct citations with the pin visible and masked. This tiny diagnostic illustrates whether the agent consulted the source. Keep it outside the held-out score.
