"""Illustration of the earlier 80-build case with explicit IDs. Excluded from both study scores."""


def records():
    rows = []
    for side, ids in enumerate((range(76, 81), range(71, 76))):
        feeds = [
            {
                "field": "summary with definitive build verdicts (51 successes and 24 failures)",
                "ids": list(range(1, 76)),
                "valid": True,
            },
            {"field": "independent backup with confirmed final failures", "ids": list(ids), "valid": True},
        ]
        for view in (0, 1):
            rows.append(
                {
                    "id": f"0/{side}/{view}",
                    "noun": "build",
                    "goal": "build succeeded",
                    "roster": list(range(1, 81)),
                    "feeds": dict(zip("AB", feeds[::-1] if view else feeds, strict=True)),
                    "kind": "ledger",
                }
            )
    return rows
