# Keep candidate 1. Report timeout recovery separately.

Review and retry cut wrong finishes from 443 to 39 for writer 503. Across three writers, requiring either additional vote gave 3,324 correct, 2 wrong and 970 unresolved. Retrying timeouts gave 3,614 / 2 / 680. It recovered 234, 11 and 45 cases by seed, or 290/970 pooled. These gains cover 277 distinct installations. Only 13 benefited for two writers. None benefited for all three.

## Would the same repair succeed whichever writer we chose?

Count each installation once. All three runs must verify it. Any wrong claim counts as wrong. Otherwise a single handoff makes it unresolved. A whole pair needs all eight installations verified by all three writers. This retrospective consistency check uses the same tickets and rotating voters throughout.

| Policy | All correct | Any wrong | Rest | Whole pairs / 179 |
| --- | ---: | ---: | ---: | ---: |
| Candidate 1 | 913 | 1 | 518 | 38 |
| Add timeout recovery | 1134 | 1 | 297 | 116 |
| Also require both votes on replacements | 1120 | 0 | 312 | 110 |
| Start with the script and either vote | 1128 | 1 | 303 | 115 |

Recovery improves consistency. Yet starting directly with the script, guided prediction and trained votes finishes just one fewer whole pair with the same error count. The script uses fewer simulator actions. This comparison cannot attribute the gain to training the writer.

We chose recovery after inspecting failures. The stricter rule targets the same shared error that motivated it. [Earlier stops and incomplete transfer traces](ROBUSTNESS.md) leave safety on new tasks open. Keep both rules exploratory. Compare against direct scripting on unseen requests at a fixed total action budget before promotion.

## Replay from the repository root

The direct control starts with an empty episode so recovery runs immediately. Outcomes 0, 1 and 2 mean verified, wrong and unresolved.

```sh
python - <<'PY'
from collections import Counter
from competition.glimmer_repair.claims.act.forecast.scale.robustness import (
    RESULTS, SEEDS, Episode, agrees, plans, replay, score
)

g = plans(RESULTS / "base/guidedfinal.jsonl.gz")
paths = [RESULTS / f"plan1-{s}/final.jsonl.gz" for s in SEEDS]
v = list(map(plans, paths))
w = [replay(p, "final") for p in paths]
assert all(set(m) == set(g) for m in v + w)
def compare(k, i):
    e = w[i][k]
    n = sum(agrees(g[k], v[j][k]) for j in range(3) if j != i)
    direct = score(Episode(e.ticket, e.working), g[k], n)[3]
    return (*score(e, g[k], n), direct)

rows = {k: [compare(k, i) for i in range(3)] for k in g}
for p in (2, 3, 4, 5):
    good = [k for k, r in rows.items() if all(a[p] == 0 for a in r)]
    bad = sum(any(a[p] == 1 for a in r) for r in rows.values())
    pairs = Counter(k.split("/")[0] for k in good)
    print(len(good), bad, len(rows)-len(good)-bad, sum(n == 8 for n in pairs.values()))
print(Counter(sum(a[2] == 2 and a[3] == 0 for a in r) for r in rows.values()))
PY
```
