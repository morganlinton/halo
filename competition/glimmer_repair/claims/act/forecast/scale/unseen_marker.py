"""Change an identity helper on an unprobed character. Require identical writer observations."""

import sys

from . import retry_review as review
from . import robustness as r
from . import world as w


class Changed(w.Episode):
    def layers(self, i):
        return super().layers(i) or [[("\u200b", "~\u200b")]]


def run(split):
    path = split + ".jsonl.gz"
    base = r.plans(r.RESULTS / "base" / ("guided" + path))
    arms = ("plan1", "compare1", "compare2")
    votes = {s: [r.plans(r.RESULTS / f"{a}-{s}" / path) for a in arms] for s in r.SEEDS}
    totals = [[0, 0, 0] for _ in range(4)]
    for seed in r.SEEDS:
        for k, saved in review.replay(r.RESULTS / f"plan1-{seed}" / path, split).items():
            if all(saved.layers(i) for i in range(2)):
                continue
            args = saved.ticket, saved.working
            old, new = w.Episode(*args), Changed(*args)
            for action, reply in saved.history:
                if old.messages() != new.messages():
                    raise ValueError("Changed prompt")
                old.step(action)
                new.step(action)
                if new.history[-1][1] != reply:
                    raise ValueError("Changed observation")
            p = base[k]
            groups = [[review.agrees(p, v[k]) for v in votes[s]] for s in r.SEEDS if s != seed]
            either = any(g[0] for g in groups)
            both = all(map(any, groups))
            result = r.score(old, p, True)
            raw = Changed(*args)
            if review.approve(new, raw.actual, p):
                accepted = new
            else:
                accepted = Changed(*args)
                if not review.retry(accepted, p) or not review.approve(accepted, raw.actual, p):
                    accepted = None
            changed = r.outcome(w.grade(accepted)) if accepted else 2
            row = (
                result[2] if either else 2,
                changed if either and new.done else 2,
                result[3] if both else 2,
                changed if both else 2,
            )
            for counts, value in zip(totals, row, strict=True):
                counts[value] += 1
    return totals


if __name__ == "__main__":
    for name in ("dev", "final"):
        sys.stdout.write(f"{name} {run(name)}\n")
