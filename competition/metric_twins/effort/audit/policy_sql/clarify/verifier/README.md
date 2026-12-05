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
from competition.metric_twins.effort.audit.policy_sql.clarify.verifier import data
root = Path("competition/metric_twins/effort/audit/policy_sql/clarify/transfer/results")
data.dump_rows(Path(os.environ["CHECK_QUESTIONS"]), data.prompts(root))
PY
git archive --format=tar.gz HEAD competition/metric_twins examples/sft/muse_glimmer halo jinja-templates/muse-glimmer scripts pyproject.toml > "$CELL_SOURCE"
for seed in 41 42 43; do
  modal run --detach competition/metric_twins/effort/audit/policy_sql/clarify/verifier/modal_run.py::compare --seed "$seed"
done
```

Replay the archived verifier answers without a GPU.

```bash
d=competition/metric_twins/effort/audit/policy_sql/clarify/verifier
python -m competition.metric_twins.effort.audit.policy_sql.clarify.verifier.score "$d/results" > /tmp/verifier.json
cmp /tmp/verifier.json "$d/results/report.json"
```
