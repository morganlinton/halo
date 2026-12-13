# When should a coding agent say “done”?

Team lead: @morganlinton · Meta post-training (`ft-meta`) · `meta-models/Muse-Glimmer-30B` · Modal and Nebius · Public fork branch `codex/glimmer-repair`

[Writeup](https://huggingface.co/spaces/morganlinton/when-should-a-coding-agent-say-done) · [Three adapters](https://huggingface.co/morganlinton/muse-glimmer-30b-code-repair) · [Training](https://huggingface.co/datasets/morganlinton/glimmer-code-repair-training) · [Evaluation](https://huggingface.co/datasets/morganlinton/glimmer-code-repair-evaluation) · [Decision table](https://huggingface.co/datasets/morganlinton/glimmer-repair-decisions)

I trained Meta Muse Glimmer with Halo LoRA to predict a requested change before editing Python code. The development-selected writer solved 40/179 held-out pairs against zero for base Glimmer on one H200. Each pair requires two requests to work on four installations each. Base exhausted its action budget. Ordinary LoRA solved 148 pairs at the same training seed.

**Training failed my safety criterion.** Across three seeds, prediction improved whole-pair accuracy by 13.97 percentage points over ordinary LoRA but produced 384 additional wrong finishes. The primary experiment, adding explicit comparison labels, lost to ordinary training (144 versus 271 of 537).

Could the same training help a reviewer catch a false claim? In a retrospective replay, I held each proposed repair fixed at the voting step. Guided base Glimmer predicted the intended behavior and a script could retry once. Two Halo-trained peers independently read the request without seeing the patch. I required at least one to agree with the guide. The vote withheld 122 wrong and 118 correct claims.

| Three writers on the same 179 pairs | Correct | Wrong | Open |
| --- | ---: | ---: | ---: |
| Writers alone | 3342 | 589 | 365 |
| Review and retry | 3442 | 124 | 730 |
| Either extra vote | 3324 | 2 | 970 |
| Both votes | 1829 | 0 | 2467 |

For writer 503, wrong counts were `443 → 39 → 1 → 0` across those stages. Guided base review and scripted retry account for 443 to 39. In the pooled retrospective replay, adding the trained vote took wrong finishes from 124 to 2 and withheld 118 correct repairs. In a separate replay of writer 503 with its proposals fixed, a plain base second opinion released 383 correct and seven wrong finishes. Two trained calls, accepting either vote, gave 1,004 correct and one wrong. Missing base plans account for 532 of the 621 additional correct releases.

I compared one prediction per reviewer on the 147 requests where all three gave usable plans. Across those 588 installations, base released 379 correct and seven wrong finishes. Adapter 547 alone released 464 correct and adapter 593 alone released 404. Neither released an error on this subset. This subset depends on the answers. When 503 reviewed the other writers, it released fewer correct repairs than base on their usable subsets.

Both errors among 3,326 accepted finishes (0.060%) repeated one reversed substitution. Writer 503 was already wrong. Scripted retry replaced writer 593’s correct repair. In two new sets the system made 32 errors in 299 approvals and two in 195. I need independent acceptance evidence before relying on votes in real repositories. Of the 970 archived handoffs, 444 already held correct code.

Wrong claims per attempt fell from 2.886% to 0.047% after voting, down 2.840 percentage points (paired 95% interval 2.025–3.678, resampling pairs within families). Counting unnecessary edits raises archived errors to 100. A simpler script with trained votes kept 212 correct and two wrong on the second new set against my 193 and two.

Reloading reproduced the submitted writer's actions. An independent fit diverged in gradient norm at step two and loss at step three and solved no whole pairs. Deterministic FlashAttention gave two identical new fits on one H200, solving 154 pairs, but not the submitted weights. Full retraining remains unverified across machines.

A [post hoc output check](glimmer_repair/claims/act/forecast/scale/EXPECTED.md) left 3,299 correct and no wrong finishes on familiar cases but failed to transfer (91 correct, nine wrong and 12 unresolved).

## Reproduce

[Full result index](https://huggingface.co/datasets/morganlinton/glimmer-code-repair-evaluation/blob/main/results.tsv) · [Controls and handoffs](glimmer_repair/claims/act/forecast/COVERAGE.md) · [Replication, transfer and overlap](https://huggingface.co/datasets/morganlinton/glimmer-code-repair-evaluation/blob/main/Replication.md) · [Attribution](submission.yaml). Reused: Halo's Glimmer recipe, Meta's weights and Nebius teacher outputs. Replication supersedes earlier fit and packaging notes, including the $7.51–$7.66 estimate. Under character renaming, no archived pair matched training. Two pairs in the first new set and four in the second did.

Use a full clone with ancestor `7229a27f`, Python 3.12 and PyYAML. `python -m competition.glimmer_repair.claims.act.forecast.scale.coverage` replays the system. Run `python -m competition.glimmer_repair.claims.act.forecast.scale.verifier controls` for the second opinions. The judged comparison scores the writer. All three greedy repeats used evaluation seed 41. Three distinct GPU seeds and a 30-minute run remain unverified. Set `GLIMMER_REPAIR_SEED` to change it. Each run records the seed and trace in `evaluation.json`. The command below downloads the root adapter to `/tmp/selected`, checks its configuration and digest, then compares base and writer alone on one H200 (42 minutes) in the [pinned image](glimmer_repair/claims/act/forecast/scale/RERUN.md).

```sh
d="${GLIMMER_REPAIR_ROOT:-.}/competition/glimmer_repair/claims/act/forecast/scale"; python -c "from huggingface_hub import snapshot_download as s; s('morganlinton/muse-glimmer-30b-code-repair', revision='6e2dd25e94f03e3a054fc144033c02b69287600a', local_dir='/tmp/selected', allow_patterns=['adapter_config.json', 'adapter_model.safetensors', 'weights.sha256'])" && cmp "$d/results/plan1-503/weights.sha256" /tmp/selected/weights.sha256 && cmp "$d/results/plan1-503/adapter_config.json" /tmp/selected/adapter_config.json && bash "$d/compare.sh" "${GLIMMER_REPAIR_OUTPUT:-$(mktemp -d)/eval}" /tmp/selected
```

Historical command transcripts use the current package paths for readability. The measurement values are unchanged.

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
