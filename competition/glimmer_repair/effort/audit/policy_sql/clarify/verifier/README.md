# Can Glimmer answer its own clarification?

The previous experiment assumed someone could always supply the right number for one concrete example. Here a second pass through Glimmer tries to supply that number. The checker sees only the request and three possible runs. It never sees the proposed SQL, reference number or scoring histories. Its reply can keep a candidate or reject every candidate. It cannot invent a missing query.

## Matched training

Generate 288 pairs of concrete arithmetic questions. Within each pair the same three runs support two meanings. Half of cases require different numbers and half coincide. Train three Halo LoRA conditions at seeds 41, 42 and 43. Single sees the 576 questions separately. Twin sees the two related questions in one conversation. Shuffled sees two unrelated questions together. Every turn includes the same system message. The exact user turns and supervised answers match as multisets. Match questions per optimizer update, epochs and inference settings. Report actual token counts. All evaluation requests stand alone.

## Freeze before evaluation

The primary quiz has eight new distinctions, two backup choices and two phrasings. For each choice there is one case where the meanings agree and another where they diverge. A complete point requires both meanings, both phrasings and both cases. Repeat with four sets of cases for 64 points and 512 individual answers. Only eight underlying distinctions drive those scores. Exact integer output only, allowing surrounding whitespace and a sign. Report invalid responses, all seeds and a small ARC regression check. Distinctions share operations with training. This measures project-written tasks.

Call pairing useful only if Twin beats both Single and Shuffled on complete points in at least two matched seeds per comparison and on average. Compare each condition to prompted original Glimmer by the same rule. A gain over base alone cannot establish a pairing effect.

## Downstream check

Reuse the frozen transfer questions and candidates from two separate sources, original Glimmer and Variety 41. Each source has three attempts per question. Use its targeted example, if one exists. Give every verifier the same examples. An invalid reply, missing example or empty surviving set counts as a decline. A final query passes only if both agents are correct on all 24 histories. Report correct, wrong, declined and pairs for voting, exact simulated replies and every verifier. Primary downstream slice is the same 48 requests as before. Report the full 64 too. These are repeated diagnostics, separate from the new arithmetic quiz.

For each candidate source call an automatic check helpful only if it reduces wrong answers relative to voting and retains at least as many correct answers in two seeds and on average. A decline is never a correct answer. Verification costs an extra model call. Original Glimmer with the same extra call controls for that cost. No checkpoint selection on either quiz. The original contest candidate stays fixed.

## Reproduce

The [equal-budget transfer study](../transfer/README.md) supplies the saved examples and candidate predictions for downstream scoring. Build question-only input locally. Use its image and volume settings and the pinned ARC input from the [retry study](../../../retry_lab/README.md). Each Modal call incurs charges for one H200. Use an empty verifier output path in the volume. Training runs inside the pinned Halo image using the original Glimmer recipe. The worker prepares training data independently of the downstream examples.

```bash
export PYTHONPATH="$PWD" CELL_SOURCE=/tmp/verifier.tar.gz CHECK_QUESTIONS=/tmp/questions.jsonl ARC_PROMPTS=/tmp/arc.jsonl
python - <<'PY'
import os
from pathlib import Path
from competition.glimmer_repair.effort.audit.policy_sql.clarify.verifier import data
root = Path("competition/glimmer_repair/effort/audit/policy_sql/clarify/transfer/results")
data.dump_rows(Path(os.environ["CHECK_QUESTIONS"]), data.prompts(root))
PY
git archive --format=tar.gz HEAD competition/glimmer_repair examples/sft/muse_glimmer halo jinja-templates/muse-glimmer scripts pyproject.toml > "$CELL_SOURCE"
for seed in 41 42 43; do
  modal run --detach competition/glimmer_repair/effort/audit/policy_sql/clarify/verifier/modal_run.py::compare --seed "$seed"
done
```

Replay the archived verifier answers without a GPU.

```bash
d=competition/glimmer_repair/effort/audit/policy_sql/clarify/verifier
python -m competition.glimmer_repair.effort.audit.policy_sql.clarify.verifier.score "$d/results" > /tmp/verifier.json
cmp /tmp/verifier.json "$d/results/report.json"
```

## Results

Every training condition improved on original Glimmer in all three seeds on the complete arithmetic quiz. Pairing failed the planned comparison. Shuffled won twice, Twin once. Original Glimmer returned minus sixteen on 180 of 512 questions. Sixteen also appears in the worked example. The [prompt check](../../../prompt_check/README.md) investigates that warning.

Only Shuffled met the downstream rule, and only with Variety 41 supplying SQL. In three passes over the same 48 requests, a vote gave 81 correct answers and 63 wrong. Shuffled kept 81 correct in total and gave 28 wrong and 35 declines. Seed 43 lost one correct answer. The check costs an extra call when candidates disagree. Original Glimmer as verifier declined every final answer on both primary panels. None of the trained verifiers met the rule with original Glimmer supplying SQL.

Each run used 121,334 tokens for Single and 121,046 for each paired arm. Every model answered the same 32 science questions correctly. That small repeated check has little power to detect a regression.

| Verifier | Complete /64 | Correct /512 | Agree /256 | Differ /256 | Invalid | ARC /32 |
|---|---:|---:|---:|---:|---:|---:|
| base | 0 | 20 | 18 | 2 | 0 | 32 |
| single-41 | 10 | 347 | 185 | 162 | 0 | 32 |
| twin-41 | 3 | 303 | 175 | 128 | 0 | 32 |
| shuffled-41 | 17 | 375 | 198 | 177 | 0 | 32 |
| single-42 | 7 | 291 | 143 | 148 | 0 | 32 |
| twin-42 | 15 | 369 | 191 | 178 | 0 | 32 |
| shuffled-42 | 7 | 306 | 158 | 148 | 0 | 32 |
| single-43 | 2 | 314 | 163 | 151 | 0 | 32 |
| twin-43 | 2 | 273 | 149 | 124 | 0 | 32 |
| shuffled-43 | 24 | 352 | 174 | 178 | 0 | 32 |

Candidate source base. Each row covers the same 48 primary transfer requests. Exact reply uses the simulator. Base in the verifier column uses original Glimmer to supply the number.

| Verifier | Correct | Wrong | Declined | Complete /12 |
|---|---:|---:|---:|---:|
| Vote alone | 17 | 27 | 4 | 0 |
| Exact reply | 22 | 11 | 15 | 1 |
| base | 0 | 0 | 48 | 0 |
| single-41 | 17 | 17 | 14 | 0 |
| twin-41 | 13 | 20 | 15 | 0 |
| shuffled-41 | 16 | 18 | 14 | 0 |
| single-42 | 13 | 19 | 16 | 0 |
| twin-42 | 17 | 15 | 16 | 0 |
| shuffled-42 | 17 | 17 | 14 | 0 |
| single-43 | 14 | 18 | 16 | 0 |
| twin-43 | 15 | 19 | 14 | 0 |
| shuffled-43 | 15 | 18 | 15 | 0 |

Candidate source variety-41. Each row covers the same 48 primary transfer requests. Exact reply uses the simulator. Base in the verifier column uses original Glimmer to supply the number.

| Verifier | Correct | Wrong | Declined | Complete /12 |
|---|---:|---:|---:|---:|
| Vote alone | 27 | 21 | 0 | 2 |
| Exact reply | 37 | 2 | 9 | 6 |
| base | 0 | 0 | 48 | 0 |
| single-41 | 26 | 10 | 12 | 5 |
| twin-41 | 22 | 9 | 17 | 4 |
| shuffled-41 | 28 | 9 | 11 | 5 |
| single-42 | 24 | 6 | 18 | 5 |
| twin-42 | 26 | 10 | 12 | 4 |
| shuffled-42 | 27 | 9 | 12 | 5 |
| single-43 | 23 | 11 | 14 | 5 |
| twin-43 | 23 | 7 | 18 | 5 |
| shuffled-43 | 26 | 10 | 12 | 4 |
