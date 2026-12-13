# What Counts as Done? · Post-training Muse Glimmer to measure coding agent success

Team lead: @morganlinton · Meta post-training (`ft-meta`) · `meta-models/Muse-Glimmer-30B` · Public branch `work`

A fix can pass its tests and still be rejected in review. I used Halo LoRA to train Glimmer to write SQL that measures these outcomes separately in coding agent logs. Glimmer receives the database schema and one question at a time.

I picked the model before testing, using the first seed of the training method that gave more consistent answers on development questions. The test used new wording and database layouts for familiar concepts. A pair counted only if both queries returned the right rows on all four logs.

| Held-out, direct answers | Base | Selected |
|---|---:|---:|
| Complete pairs /24 | 4 | 14 |
| Correct answers /48 | 19 | 36 |
| Runnable wrong answers /48 | 24 | 12 |

**Limits.** The result depends on the prompt and budget. With worked examples on a separate routing quiz, base led 9 pairs to 5. On changed requests with 8,192 tokens and a choice of response channel, base answered 29 correctly and the adapter 13. A same-seed refit solved 11 development pairs versus 14 for the original. These synthetic logs cannot rank real agents. My separate repair writer failed its safety criterion. I make no safety claim here.

[Interactive writeup](https://huggingface.co/spaces/morganlinton/what-counts-as-done) · [Fixed plan](metric_twins/effort/FINAL_PROTOCOL.md) · [All held-out results](metric_twins/effort/held_out/README.md) · [Later controls](metric_twins/effort/transfer-counts.json) · [Reused work and versions](submission.yaml)

## Reproduce

Use the entry checkout and the pinned Halo Hopper image with one H200. The command downloads the selected adapter without a token. For a staged copy set `MT_ADAPTER` to its absolute directory. Set `MT_OUTPUT` to a fresh directory outside the checkout or let the command create one. The comparison checks both files and runs both models at seeds 41, 42 and 43. The comparison took 773 seconds on Hugging Face Jobs with staged weights. I used Modal for separate tests of longer answers and ranking. I tested the new download wrapper separately on CPU. Cold runtime is unknown. For upstream, point `METRIC_TWINS_ROOT` at the full entry checkout. For offline replay use the held-out results link above.

```sh
(cd "${METRIC_TWINS_ROOT:-$PWD}" && python -B -m competition.metric_twins.effort.score --paired)
```

For the single-model command in the manifest, leave `MT_ADAPTER` unset for base or set it to `selected` to fetch the trained weights. Set `MT_SEED` for that run. The final JSON line gives complete pairs and the report path.

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
