# Can Glimmer verify that every assigned item has a verdict?

The [previous ledger case](../evidence/results/README.md) exposed a repeated mistake. A backup that fills five gaps and one that duplicates five known records received the same answer from every trained adapter. This study tests whether separating source selection from ID matching fixes that error.

See [all measured results](results/README.md) and [which pairs survived retraining](results/consistency.md). The offline viewer below includes a shortcut to incident 702, where all three ordinary source selectors used the wrong event.

## Protocol before inference

Every prompt supplies the roster, source descriptions and IDs. We assume authoritative records agree and that missing verdicts cannot be inferred. Each ID denotes one assigned item. The primary score counts a pair only when both decisions are correct in both presentations. Report all 36 pairs, false declarations of completeness on 72 incomplete prompts, unnecessary requests on 72 complete prompts and invalid outputs. Also score exact missing IDs and exact source selection where applicable. A correct decision can hide a wrong source choice.

We hold out six domains, their descriptions and both presentation templates. The 144 test prompts share 36 underlying pairs and the generator with training. Twelve identity pairs move IDs between a valid and irrelevant source while preserving the pooled histogram. Twelve meaning pairs exchange source descriptions while preserving ID lists. Twelve stability pairs change only irrelevant records, half complete. Never select a seed on these results. The older reserved quiz remains sealed.

Each arm gets the same 144 practice records, eight Halo LoRA updates and three seeds. Original Glimmer gets each of the three inference prompts. Decoding is greedy with the existing 256-token ceiling. The primary intervention compares ordinary source selection plus deterministic reconciliation with direct decisions. The untrained source selector isolates the added value of training. Naming missing IDs before answering tests whether explicit output alone suffices. Compare paired and shuffled source training within seed to isolate matching. Also report ordinary source training. Only the two conversation arms exactly match rendered tokens and answer inventory together. Direct, witness, source, shuffled and paired use 33,098, 35,668, 36,770, 33,962 and 33,962 tokens respectively.

The calculator gets the visible roster, a mapping of letters to ID lists and the model's chosen letters. It computes the roster minus their union. It receives no source validity flags. The model must decide which fields establish the endpoint. A bad choice can still produce a wrong result. This tests a structured interface with supplied record boundaries. It does not parse arbitrary logs or establish which agent to deploy.

## Reproduction

From the checkout root use Python 3.12. The training command uses the pinned Glimmer Halo image on one H200. Use fresh directories. Compare the build digests with frozen.json. Only the eight generated JSONL files are needed as GPU inputs. Keep the repository source, training script, recipe and chat template available.

```bash
m=competition.glimmer_repair.effort.choices.coverage
python -m "$m.build" /tmp/coverage
bash competition/glimmer_repair/effort/choices/coverage/run.sh /tmp/coverage /tmp/coverage-results
python -m "$m.score" /tmp/coverage-results
python -m unittest "$m.test_coverage"
```

## Secondary question change test

After launching training and before reading any predictions, we wrote 16 additional pairs by hand. Keep the full record collection fixed. Change which outcome the engineer needs, such as initial approval versus actual merge. Repeat with source letters reassigned. Twelve pairs require a changed decision. Four keep the same decision. Some fields establish two outcomes. One question has no eligible source. The primary study never includes these cases. Apply the same scoring to every saved adapter without further training. Require correct decisions for both goals under both assignments. Also check the exact source set because an incorrect source can yield the right decision.

```bash
python -m "$m.switch" /tmp/switch
bash competition/glimmer_repair/effort/choices/coverage/switch.sh /tmp/switch /tmp/coverage-results /tmp/switch-results
python -m "$m.switch" /tmp/switch-results --score
```

## Worked examples as a prompt control

After the original model copied sample IDs outside the roster, we added a separate prompt check on both studies. Four complete demonstrations come only from training. They include two complete reports and two incomplete reports. We replace the short output example with explicit formatting instructions. This changes the prompt and context length. All models in a given arm receive the same demonstrations. Keep the original scores visible. Compare each trained model to the original with the same interface. The additional check is exploratory.

The second job bundles the unchanged question change test and both controls. Use the same switch.sh command with the bundled inputs, then split its outputs.

```bash
python -m "$m.controls" /tmp/bundle
bash competition/glimmer_repair/effort/choices/coverage/switch.sh /tmp/bundle /tmp/coverage-results /tmp/bundle-results
python -m "$m.controls" /tmp/bundle-results --unpack-to /tmp/groups
python -m "$m.switch" /tmp/groups/switch --score
python -m "$m.score" /tmp/groups/examples
python -m "$m.switch" /tmp/groups/switch-examples --score
```

## Replay and illustration

The final bundle appends an illustration to the unchanged 272 prompts per interface. In the earlier 80-build story, the summary covers IDs 1 through 75. Give the model explicit IDs and ask only about coverage. Five backup failures either cover 76 through 80 or duplicate 71 through 75. Exchange source letters and repeat. This changes the interface and supplies structured IDs. It is an illustration outside both study scores. The first 272 prompts still match controls.json and the full files match combined.json.

Run the CPU checks from the checkout root. The verifier rebuilds inputs, replays scores from archived outputs, checks training metadata and cross-checks missing IDs with SQLite. It does not repeat GPU inference. The viewer works offline.

```bash
python -m "$m.verify"
python -m "$m.explorer" competition/glimmer_repair/effort/choices/coverage/results /tmp/coverage.html
```
