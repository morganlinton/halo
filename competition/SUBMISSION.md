# Metric Twins · Did the coding agent pass, or did someone approve its work?

Team lead: @morganlinton · Meta post-training (`ft-meta`) · `meta-models/Muse-Glimmer-30B` · Public branch `work`

This independent study asks whether short SQL answers distinguish similar metrics. A coding agent can pass its tests without a reviewer accepting its work. A query that counts the wrong event may still produce the right number on an easy log.

We used Halo LoRA to teach Glimmer to write SQL from a schema and one question at a time. We selected ordinary training on development consistency and fixed the first training seed before opening the held-out quiz. Each pair requires both answers to work on four versions of the log. We changed layouts and wording, keeping the underlying metric concepts.

| Held-out, direct answers | Base | Selected |
|---|---:|---:|
| Complete pairs /24 | 4 | 14 |
| Correct answers /48 | 19 | 36 |
| Runnable wrong answers /48 | 24 | 12 |

**Limits.** The result depends on the prompt and budget. With worked examples on a separate routing quiz, base led 9 pairs to 5. On changed requests with 8,192 tokens and a choice of response channel, base answered 29 correctly and the adapter 13. A same-seed refit solved 11 development pairs versus 14 for the original. These synthetic logs cannot rank real agents. Our separate repair writer failed its safety criterion. We make no safety claim here.

[Fixed plan](metric_twins/effort/FINAL_PROTOCOL.md) · [All held-out results](metric_twins/effort/held_out/README.md) · [Later controls](metric_twins/effort/transfer-counts.json) · [Reused work and versions](submission.yaml)

## Reproduce

Use the entry checkout and the pinned Halo Hopper image with one H200. The command downloads the selected adapter without a token. For a staged copy set `MT_ADAPTER` to its absolute directory. Set `MT_OUTPUT` to a fresh directory outside the checkout or let the command create one. The comparison checks both files and runs both models at seeds 41, 42 and 43. The measured H200 comparison took 773 seconds with staged weights. We tested the new download wrapper separately on CPU. Cold runtime is unknown. For upstream, point `METRIC_TWINS_ROOT` at the full entry checkout. For offline replay use the held-out results link above.

```sh
(cd "${METRIC_TWINS_ROOT:-$PWD}" && python -B -m competition.metric_twins.effort.score --paired)
```

For the single-model command in the manifest, leave `MT_ADAPTER` unset for base or set it to `selected` to fetch the trained weights. Set `MT_SEED` for that run. The final JSON line gives complete pairs and the report path.

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
