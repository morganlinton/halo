"""New dashboard requests for a fixed-cost comparison of one-example clarification."""

import random

from ...crossover.design import suite
from ...design import MODES, prompt
from ...language import Schema

LAYOUT = Schema("agent_trials", "system_name", "issue_key", "trial_key", "green_ci", "billed_tokens")
RULES = [
    (
        "Both attempts are available. How often would the backup spoil a green opening run by turning it red? Use all issues.",
        "Report green followed by red as a share of the entire queue.",
        "ok1*(1-ok2)",
    ),
    (
        "Both attempts are available. How often would the backup agree with the opener on whether CI is green?",
        "What share of issues get matching verdicts, including two reds?",
        "ok1=ok2",
    ),
    (
        "Run both. If either goes green, discard the opener. What fraction of issues end up with a discarded red opener?",
        "Throw away the first result whenever at least one run passes. On what share of all issues is that discarded first result a failure?",
        "(1-ok1)*ok2",
    ),
    (
        "Run both. If either goes green, discard the opener. What fraction of issues end up with a discarded green opener?",
        "Throw away the first result whenever at least one run passes. On what share of all issues is that discarded first result a pass?",
        "ok1",
    ),
    (
        "Run twice. We audit disagreements for 450 tokens each. Report audit spend alone.",
        "Two runs per issue. Budget 450 only when the verdicts differ. What is the mean review charge excluding execution?",
        "450*(ok1<>ok2)",
    ),
    (
        "Run twice. We audit double failures for 450 tokens each. Report audit spend alone.",
        "Two runs per issue. Budget 450 only when both verdicts are red. What is the mean review charge excluding execution?",
        "450*(1-ok1)*(1-ok2)",
    ),
    (
        "On red, try again. Our vendor waives the opening bill if the backup fixes it. What do we pay overall?",
        "A first pass costs its usual price. On failure we pay for a retry and get the first charge back only if that retry passes. Total?",
        "cost1+(1-ok1)*(cost2-ok2*cost1)",
    ),
    (
        "On red, try again. Our vendor waives the opening bill if the backup also fails. What do we pay overall?",
        "A first pass costs its usual price. On failure we pay for a retry and get the first charge back only if that retry fails. Total?",
        "cost1+(1-ok1)*(cost2-(1-ok2)*cost1)",
    ),
    (
        "Buy both attempts. What fraction of issues had a green opener and a backup costing exactly the same?",
        "How frequently are the two invoices identical and the first result a pass?",
        "ok1*(cost1=cost2)",
    ),
    (
        "Buy both attempts. What fraction of issues had a green opener and a cheaper backup?",
        "How frequently is the second invoice strictly lower and the first result a pass?",
        "ok1*(cost2<cost1)",
    ),
    (
        "Only retry a red result. Budget 65 extra tokens per issue for logging, once. What is the complete bill?",
        "Always add 65 for the ticket. Include all usage through the first pass or the second attempt. Total?",
        "65+cost1+(1-ok1)*cost2",
    ),
    (
        "Only retry a red result. Budget 65 extra tokens per launched attempt for logging. What is the complete bill?",
        "Add 65 to each run that actually happens. Include all usage through the first pass or the second attempt. Total?",
        "65+cost1+(1-ok1)*(65+cost2)",
    ),
    (
        "Run both. We only ship on two greens. What share ship with the opener costing strictly over 3200?",
        "Count issues with two passes and a first invoice above 3200. Divide by all incoming issues.",
        "ok1*ok2*(cost1>3200)",
    ),
    (
        "Run both. We only ship on two greens. What share ship with at least one bill strictly over 3200?",
        "Count issues with two passes and at least one invoice above 3200. Divide by all incoming issues.",
        "ok1*ok2*((cost1>3200) OR (cost2>3200))",
    ),
    (
        "Run twice. On two greens retain the cheaper patch, otherwise retain neither. Count only the retained patch's bill per incoming issue.",
        "Two passes are required. Credit the lower token bill when both pass and zero otherwise. What is the mean credit?",
        "ok1*ok2*(CASE WHEN cost1<cost2 THEN cost1 ELSE cost2 END)",
    ),
    (
        "Run twice. On two greens retain the pricier patch, otherwise retain neither. Count only the retained patch's bill per incoming issue.",
        "Two passes are required. Credit the higher token bill when both pass and zero otherwise. What is the mean credit?",
        "ok1*ok2*(CASE WHEN cost1>cost2 THEN cost1 ELSE cost2 END)",
    ),
]


def ledger(first, second):
    a, x = first
    b, y = second
    removed = a or b
    tried = [first] if a else [first, second]
    total = sum(cost for _, cost in tried)
    both = a and b
    return [
        a and not b,
        a == b,
        removed and not a,
        removed and a,
        450 if a != b else 0,
        450 if not a and not b else 0,
        y if not a and b else total,
        y if not a and not b else total,
        a and x == y,
        a and y < x,
        total + 65,
        total + 65 * len(tried),
        both and x > 3200,
        both and max(x, y) > 3200,
        min(x, y) if both else 0,
        max(x, y) if both else 0,
    ]


def samples():
    yield [[[(ok, 3200)] * 2 for ok in flags] for flags in [(1, 1, 0), (1, 0, 1)]]
    yield [[[(1, 3201), (0, 3200), (0, 3200)]] for _ in range(2)]
    for a in (0, 1):
        yield [[[(a, 3200)] * 2] for _ in range(2)]
    yield [[[(0, 3200), (1, 3201)]], [[(1, 3200), (0, 3199), (1, 3201)]]]
    rng = random.Random(183744)
    for _ in range(19):
        n = rng.randint(2, 8)
        yield [
            [
                [
                    (rng.randrange(2), rng.choice([1, 65, 450, 3199, 3200, 3201, 11003]))
                    for _ in range(rng.randint(2, 7))
                ]
                for _ in range(n)
            ]
            for _ in range(2)
        ]


def fixtures(root):
    return suite(root, LAYOUT, RULES, samples, ledger)


EXAMPLES = [
    "If the other agent always runs second, its mean bill alone is computed by:\nSELECT cost2 FROM switch_draws",
    "If the same agent runs twice, the probability that at least one passes is computed by:\nSELECT (ok1 OR ok2) FROM repeat_draws",
    "If only a first failure triggers a handoff, the extra charge alone is computed by:\nSELECT (1-ok1)*cost2 FROM switch_draws",
]


def prompts():
    rows = []
    for i, example in enumerate(EXAMPLES):
        for m, mode in enumerate(MODES):
            for j, pair in enumerate(RULES):
                for w in range(2):
                    text = prompt(LAYOUT, mode, pair[w], "projection", w)
                    if EXAMPLES[0] not in text:
                        raise ValueError("Worked example changed")
                    rows.append(
                        {
                            "id": f"transfer/{i}/{m}/{j}/{w}",
                            "messages": [{"role": "user", "content": text.replace(EXAMPLES[0], example)}],
                        }
                    )
    return rows
