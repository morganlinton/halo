# What if Glimmer can choose how to answer?

All earlier SQL comparisons force the start of a user-facing reply. This is an important limit on the base comparison. Here we let Glimmer choose the next recipient using the pinned Halo template and its default high reasoning strength. We also run the forced direct prefix at the same larger cap. Compare original Glimmer and the fixed original SQL adapter in both modes on all 64 explicit prompts. These prompts reuse the new-layout diagnostic after its wording change. No tuning or selection follows from these results.

Use seed 41, greedy batches of four and a total cap of 1,024 generated tokens per request, including any private calculation. Keep only the final user reply, token count, whether an internal turn occurred, whether the sequence hit the cap and whether a user reply was found. Missing replies fail. Grade any visible answer at the cap with the usual SQL scorer. Keep original 256-token results separate. A different batch generation length can affect numerical decoding.

Primary comparison is complete pairs with free recipient choice on the changed meanings. Require more pairs, fewer runnable errors and no increase in unusable outputs to claim transfer. Report both halves, both modes, singles, token costs, truncation and failures, including any reversal of the direct comparison. This is one adapter on reused data. It cannot establish a general advantage over a reasoning model.

## Extension fixed after observing truncation

Original Glimmer used all 1,024 tokens on every free run without producing a user message. The selected adapter answered directly every time. Thus the short cap mostly measures whether an answer arrives. To examine this limitation, repeat free generation with an 8,192-token cap for both models on the entire 32-request changed half. Keep the same comparison rule. Report this extension separately. Do not replace the short results. Do not infer the accuracy of unfinished answers. No further increases are planned.

The first local replay encountered a worker exception on an empty answer. SQLite treats an empty or comment-only statement as having no result description. The worker now returns invalid SQL in that case. A regression test covers both inputs and the original empty result set check remains. No model prediction changed.

## Results

The larger budget reversed the result. On 32 changed requests with 8,192 tokens available, original Glimmer chose an internal calculation every time. It returned 29 correct answers and ran out of room three times. It solved six of eight complete pairs. The selected adapter answered directly every time. It solved two complete pairs, with 13 correct, nine runnable errors and ten unusable answers. The transfer rule failed.

At 1,024 tokens original Glimmer never reached a user reply when free to choose the recipient. With the direct prefix at the same cap it got 13 of 32 right, tying the selected adapter on individual answers. The longer original run generated 161,302 tokens across these requests. The selected adapter used 2,195. Generated tokens omit inputs and serving overhead. These counts do not measure speed or money. The result limits the original claim to the tested direct-answer setting.

| Cap | Mode | Model | Meanings | Complete /8 | Correct /32 | Wrong | Unusable | Tokens | Internal turn | User reply | Hit cap |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1024 | free | base | familiar | 0 | 0 | 0 | 32 | 32768 | 32 | 0 | 32 |
| 1024 | free | base | changed | 0 | 0 | 0 | 32 | 32768 | 32 | 0 | 32 |
| 1024 | free | selected | familiar | 5 | 25 | 1 | 6 | 1712 | 0 | 32 | 0 |
| 1024 | free | selected | changed | 2 | 13 | 9 | 10 | 2195 | 0 | 32 | 0 |
| 1024 | direct | base | familiar | 2 | 20 | 8 | 4 | 3409 | 0 | 32 | 0 |
| 1024 | direct | base | changed | 0 | 13 | 9 | 10 | 6773 | 0 | 32 | 0 |
| 1024 | direct | selected | familiar | 4 | 26 | 2 | 4 | 1587 | 0 | 32 | 0 |
| 1024 | direct | selected | changed | 2 | 13 | 10 | 9 | 2134 | 0 | 32 | 0 |
| 8192 | free | base | changed | 6 | 29 | 0 | 3 | 161302 | 32 | 29 | 3 |
| 8192 | free | selected | changed | 2 | 13 | 9 | 10 | 2195 | 0 | 32 | 0 |

See the [fallback replay](ROUTING.md) for the tradeoff when an application tries a short answer first.

## Reproduce

Run the first block for CPU replay. The second requires the private volume setup from the parent study, with the original selected weights under selected. The two Modal commands each incur H200 charges. Use unused output paths. Copy weights.txt and the two prediction files from channel-check-v1 into results, and from channel-long-v1 into extended, before scoring live predictions.

```bash
p=competition/glimmer_repair/effort/audit/prompt_check/channel
m=competition.glimmer_repair.effort.audit.prompt_check.channel
python -m "$m.score" "$p/results" >/tmp/channel-short.json
python -m "$m.score" "$p/extended" extended >/tmp/channel-long.json
```

```bash
export PYTHONPATH="$PWD" CELL_SOURCE=/tmp/channel-source.tar.gz
git archive --format=tar.gz HEAD competition/glimmer_repair/muse/predict.py jinja-templates/muse-glimmer "$p/predict.py" > "$CELL_SOURCE"
python - <<'PY'
from pathlib import Path
from competition.glimmer_repair.generate import dump_rows
from competition.glimmer_repair.effort.audit.prompt_check.channel.score import prompts
dump_rows(Path("/tmp/channel-short.jsonl"), prompts())
dump_rows(Path("/tmp/channel-long.jsonl"), [r for r in prompts() if int(r["id"].split("/")[1]) >= 8])
PY
CHECK_QUESTIONS=/tmp/channel-short.jsonl modal run --detach "$p/modal_run.py::compare"
CHECK_QUESTIONS=/tmp/channel-long.jsonl modal run --detach "$p/modal_run.py::compare" --limit 8192
```
