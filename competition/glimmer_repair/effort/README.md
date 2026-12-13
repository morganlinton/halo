# When should a coding agent say “done”?

The [routing audit](audit/README.md) compares worked prompts, fresh training and the effect of SQL errors on model choice. Its [results](audit/results/README.md) include a transfer loss.


Start with the [held-out results](held_out/README.md), [90-second walkthrough](WALKTHROUGH.md) and [fixed comparison plan](FINAL_PROTOCOL.md). For the saved candidate, run `bash competition/glimmer_repair/effort/score_selected.sh /tmp/mt-reproduce /path/to/checkpoint` in the pinned image. Supply the directory containing the selected adapter files. This scores the original and selected models at all three inference seeds.


**Teaching AI to measure AI**

How often did an agent pass on the first try? How often did it pass with retries? We ask Glimmer to write one SQL query per question. Each pair covers retries, review acceptance, spending or success rates. Model and effort are grouping columns. The agents and their logs are fictional.

## Development comparison

We compare unmodified Glimmer with two Halo LoRA recipes using seeds 41, 42 and 43. Both recipes teach the same 192 answers. Ordinary training uses separate conversations (64,700 tokens). Paired training puts the two related questions in one conversation (64,604 tokens). Both train on every assistant answer. At inference each question stands alone with identical greedy decoding and a 256-token limit.

The primary score counts both answers correct on all four databases, out of 16 development pairs. Report every seed, single answers, valid SQL and errors. Each pair agrees on the simple database and differs on the mixed database. An independent Python calculation checks every reference answer. A runnable wrong query measures an error, without implying a confidence score.

The split hashes in seal.json cover tasks and logical database contents. Training, development and the reserved 24-pair quiz use separate layouts, wording families and projects. Examples share metric definitions and repeat forms within each split. Treat scores as descriptive. This pilot contains no ambiguous prompts and cannot rank real coding agents.

## Try the prototype

```bash
python -m competition.glimmer_repair.effort.demo /tmp/effort.html
python -m unittest competition.glimmer_repair.effort.test_trials
```

Open the HTML file locally. All trial data are synthetic. Finch and Heron are fictional. The calculator has no learned component. It gives a checkable answer for each policy on this fixed set of ten issues.

With one attempt and an 80% pass requirement, Finch high passes eight issues for 80 cents. Allow one retry and Finch low passes eight for 42 cents. At 90% with retries, Heron low wins. A tight deadline can leave no qualifying setting. The calculator charges failed work, stops after success, counts each issue once, keeps ties and rejects unmatched issue sets.

## Reproduce the coding workflow comparison

Run from the repository root. The CPU commands use Python 3.12 and the existing SQLite sandbox. Linux needs libseccomp. Choose a fresh output directory.

```bash
python -m unittest competition.glimmer_repair.effort.test_workflows
python -m competition.glimmer_repair.effort.workflows /tmp/mt-dev dev
```

Inside the Halo Hopper image on one H200, the following command builds training and development data, runs the original model, trains six adapters and scores each one. It uses the Glimmer recipe from Halo revision `db5cca3f2f529557a50dc9c76d116469dfbbdb32`, model revision `1297fd7dfeac4598948a5d15886968435c81c2b7` and image digest `public.ecr.aws/whitecircle/halo@sha256:aaeab65bf047504335f83964f88e41575e0d7d4b7e3562392b68f297701425c5`. This is the full development experiment. The original job separated GPU prediction and local CPU scoring.

```bash
bash competition/glimmer_repair/effort/compare.sh /tmp/mt-comparison
```

To score a saved prediction file, pass the generated development directory and the JSONL file. To build the offline demo, pass one or more prediction files after the output path.

```bash
python -m competition.glimmer_repair.effort.grade /tmp/mt-dev /tmp/mt-comparison/base.jsonl
python -m competition.glimmer_repair.effort.replay /tmp/mt-dev /tmp/glimmer-repair.html /tmp/mt-comparison/{base,vanilla-41,paired-41}.jsonl
```

## Wording check

After inspecting original Glimmer's development errors, we added two exploratory checks. First, swap the two development phrasings for each metric while keeping each database fixed. Count pairs correct under both phrasings, out of 16. Second, append “Report the answer in cents.” to the eight original cost prompts. Compare with the four original cost pairs. Some original questions leave the output unit implicit. Both checks reuse development data and leave the original scores intact.

```bash
python -m competition.glimmer_repair.effort.wording /tmp/mt-dev --export /tmp/wording.jsonl
python -m competition.glimmer_repair.muse.predict /tmp/wording.jsonl /tmp/base-wording.jsonl
python -m competition.glimmer_repair.effort.wording /tmp/mt-dev --predictions /tmp/base-wording.jsonl
```

For each trained model add `--adapter /path/to/checkpoint` to prediction and use a separate output file.

## Replay the evidence without a GPU

The [development results](results/README.md) include every prediction. From the repository root, use a fresh directory and run the following commands on native Linux or macOS. The demo opens offline in a browser.

```bash
D=$(mktemp -d)
R=competition/glimmer_repair/effort/results
python -m competition.glimmer_repair.effort.workflows "$D/dev" dev
python -m competition.glimmer_repair.effort.report "$D/dev" "$R" > "$D/report.json"
diff "$R/report.json" "$D/report.json"
python -m competition.glimmer_repair.effort.replay "$D/dev" "$D/demo.html" "$R"/original/*.jsonl
```

To evaluate a new adapter in the Halo image on native Linux, run `bash competition/glimmer_repair/effort/evaluate.sh /tmp/fresh-eval --adapter /path/to/checkpoint`. Omit the adapter argument to evaluate the original model. The SQLite worker stops if the operating system cannot enforce its sandbox, as can happen under x86 emulation on an ARM Mac.

## Practice counting the right thing

Run `python -m competition.glimmer_repair.effort.keys /tmp/key-practice` to build a separate training supplement. It asks how many work items passed and how many build environments saw a pass. Two issues can pass in one environment. One issue can also pass in two environments. The catalog key identifies the work item in half the examples and the environment in the rest. A field description explains both IDs. The generator emits separate and paired conversations with the same answers. These examples were created after the first comparison and have no model scores yet.

## Check separation and stage the candidate

Run `python -m competition.glimmer_repair.effort.overlap` to reproduce the [template comparison](overlap.json). It compares the original generator's schema declarations, sentence frames, metric phrases and full questions without running a model. It replaces repository names with a common word, folds case and ignores punctuation. No normalized item matches across splits. The closest training and reserved question share about 17% of the distinct adjacent word pairs in their union. The 80% flag is a diagnostic. Similar meanings and SQL operations recur by design. This check covers the selected training corpus and original question forms. It cannot rule out semantic similarity.

Stage the selected weights and both original training formats outside the checkout. Supply the adapter directory with the pinned base model's LICENSE, and the inputs directory produced by `effort.prepare`. The command checks every training file and adapter hash, includes only named files and refuses to overwrite an existing package. Review the draft cards before publication. Evaluation data and the writeup are separate.

```bash
python -m competition.glimmer_repair.effort.stage /tmp/selected /tmp/mt-comparison/inputs /tmp/candidate
(cd /tmp/candidate && sha256sum -c SHA256SUMS)
```

## Assemble the contest materials

Add `--include-evaluation` to the staging command to create a separate evaluation dataset. Its archive holds the reference SQL and databases. Only the prompt file goes to the analyst. The checksum list covers all three folders.

The [reserved protocol](FINAL_PROTOCOL.md) distinguishes scoring a saved adapter from retraining. Inside the pinned image, `bash competition/glimmer_repair/effort/reproduce.sh /tmp/fresh-run` trains the ordinary seed 41 recipe and evaluates the original and fresh models. It opens the reserved split. Use the development commands above for experimentation. Fresh training can produce different results, as the [rehearsal](rehearsal/README.md) shows.

The offline explorer also accepts held-out predictions. Supply the generated quiz folder, an HTML destination and complete prediction files to `effort.replay` with `--split test`. Select a square to inspect both questions. A missed square opens the first log that exposed an error. Switch logs to find cases where a wrong query happens to return the right answer.

## Build the interactive evidence preview

Run `python -m competition.glimmer_repair.effort.show /tmp/glimmer-repair-preview` from the repository root. Choose a fresh destination. Open `index.html` and toggle between attempts and tickets. Follow the link to inspect every pair, including examples that only looked correct on the easy log. The builder reads the recorded predictions, runs SQLite locally and checks each displayed total against the held-out report. The preview is a supporting exhibit for the participant’s writeup.

## Check the staged files

Run `python -m competition.glimmer_repair.effort.preflight /tmp/candidate` after staging with `--include-evaluation`. It checks the file inventory, hashes, cards, selected adapter, training inputs, sealed prompts and logical SQLite contents. It reports incomplete publication fields and exits with status 1 while those remain. A private draft should have outstanding fields. The check reads local files only. Verify public access, licensing, branch selection and the submission checklist separately.
