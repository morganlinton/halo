# Does naming the mismatch help Glimmer make the edit?

[When does Glimmer act on a failed example?](FINDINGS.md) compares six Halo runs and tests what happens when the request reverses.

In the earlier prediction study, four correct predictions contradicted the actual output. Glimmer stopped in all four cases. This study gives it a concrete customer example and teaches it to compare each output before choosing the next action.

## Frozen design

Nebius Token Factory supplied the ticket prose. GLM-5.4 wrote 18 practice tickets. DeepSeek V4.1 Flash 1017 fast wrote 16 quiz tickets in a separate conversation. The JSON files record model IDs, prompts, accepted rows and quiz cleanup. We supplied the operation families and distinct marker lists. An earlier GLM request exhausted its response without a usable answer and contributed no data. No generated code runs. Local specifications compute expected outputs, construct installations and supervise the edits. Regex checks and independent CPython execution cross-check the results.

Each ticket has four environments with identical visible starting files, passing smoke checks and instructions. Each of two installed helpers independently implements the requirement or passes its input through. The agent can run the customer example, edit either Python expression, check and stop. Extra edits can break working behavior. The model receives actual output without a correctness label. The full condition supplies the customer's required output up front. This is a public acceptance example, deliberately easier to interpret than the earlier prediction task. Private tests include mixed case, internal markers, repeated markers and Unicode.

Training contains prefix removal, suffix removal and collapsing doubled markers. The quiz changes all markers and wording and adds expansion. Each method sees the same 72 episodes and 360 decisions. Direct supervision uses a neutral prefix. Comparison supervision replaces that prefix after a probe with two bits saying which outputs are wrong. The rest of the action sequence is identical. Past model actions remain visible in both arms. There is no automatic correction, forced probe or stop veto.

Use the pinned Glimmer 30B and Halo LoRA recipe, seeds 41, 73 and 107, one epoch and 20 updates. Check total formatted tokens within 5% before training. Give all models the same prompt within each condition, seven actions, greedy decoding and 48 tokens per action. Include original Glimmer and the earlier recovery adapter at seed 41 as context. The matched direct arm controls for learning the action format.

Primary outcome is the number of tickets with all four installations verified out of 16. Verified requires correct code, an agent-requested passing check on the final version and DONE. Count false completions, timeouts, preservation on the 16 working starts and transfer on the 16 expansion cases. Call comparison supervision helpful only if it wins on whole tickets in at least two seeds, improves total verified finishes and does not increase total false completions. Report every seed. Repeating the same quiz does not multiply the number of independent specifications.

For both trained arms, mask probe outputs in one replay and omit the customer's expected output in another. Masked logs retain actual observations for auditing. These are diagnostic replays on the same tasks. A claim about using evidence needs a drop when it is hidden. A gain confined to explicit examples only supports that setting. No quiz outputs may enter training. This work is exploratory and leaves the selected reviewer unchanged.

## Reproduce

Run from the checkout root. The first group exports data, checks the archived experiments and builds a local viewer without a model download. Use a new export directory. The quiz has 64 initial prompts but each episode is interactive. Only the two files under training are SFT inputs.

```sh
m=competition.glimmer_repair.claims.act.evidence
python -m "$m.export" /tmp/evidence-data
python -m "$m.verify"
python -m "$m.diagnose" > /tmp/first-probe.json
python -m "$m.replay" /tmp/evidence.html
```

The next group uses one H200 in the pinned Halo image. Use a fresh output directory. The training command uses the repository's Glimmer recipe and writes the exact resolved configuration alongside each adapter. The earlier recovery comparison additionally needs the separate recovery-41 checkpoint from the preceding study.

```sh
set -eu
m=competition.glimmer_repair.claims.act.evidence
out=$(mktemp -d)
python -m "$m.practice" "$out/practice" --measure "$out/training.json"
python -m "$m.run" "$out" base
for seed in 41 73 107; do
  for arm in direct compare; do
    name="$arm-$seed"
    python -m "$m.run" "$out" "$name" --train "$out/practice"
    python -m "$m.run" "$out" "$name" --adapter "$out/$name" --conditions full blind infer
  done
done
```

Score any fresh trace with the command below, substituting the path from the run. It reconstructs restricted edits from actions and independently executes the resulting Python on observed and private examples. The private Modal job alternates training order and checks the previous checkpoint digest. The reference image is `public.ecr.aws/whitecircle/halo@sha256:aaeab65bf047504335f83964f88e41575e0d7d4b7e3562392b68f297701425c5`. The model is `meta-models/Muse-Glimmer-30B` at `1297fd7dfeac4598948a5d15886968435c81c2b7`.

```sh
python -c 'import json,sys; from pathlib import Path; from competition.glimmer_repair.claims.act.evidence.score import report; print(json.dumps(report(Path(sys.argv[1]), independent=True), indent=2))' "$out/compare-41.jsonl"
```

## Reading the controls

The first-probe diagnostic was added after launch. It counts a helpful next action when an edit reduces the number of mismatches on the example without introducing another. When both outputs already match, checking or finishing an already checked version counts. This local measure can reward an edit that later fails private inputs. The primary score still requires a verified finish on all four installations. Identical histories through the first probe exclude runs that already differed before seeing its output.

A training example ends with one assistant action. Each practice trajectory starts by probing, repairs one mismatch at a time, probes again after each edit, checks the final code and stops. The model can take other actions at evaluation. The agent edits at most one string method per function. Basic checks run on two neutral inputs. The example in the full prompt gives the exact desired output. The withheld-output control still sees its own edits and the neutral check results. Original Glimmer and the previous adapter have no practice with this exact interface.

The two generators ran in separate blank Nebius Playground conversations. The accepted training and quiz records are packaged so reproduction needs no Nebius account. We recorded the endpoint aliases as displayed, with no immutable provider revision available. We supplied the task structure, marker lists and correction rules. Separate generators do not make the 64 variants independent. This is a small controlled test of acting on evidence.

## Reversing the request

We designed this follow-up after seeing the first comparison checkpoint on the original quiz. It cannot change that study's decision. Freeze all six adapters. Run original Glimmer and all six once with the full example, identical decoding and no new training. The new operation maps either of two delimiters to one of them. Both tools change the example. For each installation, reverse the requested delimiter while holding the probe input, installed code and actual output fixed.

Count both directions verified out of 32 installation pairs and all eight variants verified out of eight contexts. Also require edits to target exactly the initially wrong tools in a stricter count. A redundant normalization on both tools can solve this task without inspecting either one. The stricter count tests selective editing. Report failures and timeouts too. This diagnostic uses one operation and explicitly supplies the desired output. It cannot establish general coding ability.

The paired tickets came from a fresh DeepSeek conversation on Nebius. The saved prompt and three noun substitutions are in challenge.json. Two empty responses across the studies were discarded before scoring. Replay the frozen traces with `python -m competition.glimmer_repair.claims.act.evidence.challenge_score`. For new checkpoints use the regular rollout with challenge.sessions as the state factory. The private challenge launcher requires the original adapter hashes.

After the six training runs above, run the reversal test on those new checkpoints and save all predictions outside the checkout. Omit `--fresh` to require byte-identical archived weights. The offline viewers use the archived scores and traces.

```sh
python -m "$m.challenge_run" "$out/reversed" "$out" --fresh
python -m "$m.challenge_score" --root "$out/reversed" --record
python -m "$m.replay" "$out/first.html"
python -m "$m.reversals" "$out/reversed.html"
```

### Follow-up without a worked example

After seeing the reversal scores, repeat all seven checkpoints with only the expected output sentence removed. Keep the same requests, installations, observations, decoding and scoring. Compare both directions verified with exactly the needed tools edited. Report all seeds and timeouts. This is an exploratory repeat on known tickets. No weight or prompt tuning follows from it here.

```sh
python -m "$m.challenge_run" "$out/inferred" "$out" --fresh --infer
python -m "$m.challenge_score" --root "$out/inferred" --record
```

Replay the archived repeat with `python -m competition.glimmer_repair.claims.act.evidence.challenge_score --root competition/glimmer_repair/claims/act/evidence/results/inferred`. Both reversal conditions appear in the same viewer.
