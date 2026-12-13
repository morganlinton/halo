"""Question pairs and scalar labels for one concrete draw. No SQL or learned labels."""


def practice(n, a, x, b, y):
    total = x + y
    return [
        (
            (f"Is the opener green under {n} tokens?", int(a and x < n)),
            (f"Is the backup green under {n} tokens?", int(b and y < n)),
        ),
        (("Run both. Did either succeed?", int(a or b)), ("Run both. Did both succeed?", int(a and b))),
        (
            ("Charge the backup only after a miss. Backup cost alone?", y if not a else 0),
            ("Charge the backup only after a rescued miss. Backup cost alone?", y if not a and b else 0),
        ),
        (("Try again on failure. Total cost?", x if a else total), ("Always run twice. Total cost?", total)),
        (
            (f"First pass earns {n}. Deduct opening cost. Net?", n * a - x),
            (f"Backup pass earns {n}. Deduct backup cost. Net?", n * b - y),
        ),
        (("Did the backup rescue a failure?", int(not a and b)), ("Did the backup spoil a win?", int(a and not b))),
        (
            (f"Buy backup only if the opening cost exceeds {n}. Total bill?", total if x > n else x),
            (f"Buy backup only if the opening cost reaches {n}. Total bill?", total if x >= n else x),
        ),
        (("Run twice. Did the results agree?", int(a == b)), ("Run twice. Were both red?", int(not a and not b))),
        (
            (f"Run both. Is the sum at most {n}?", int(total <= n)),
            (f"Run both. Is each bill at most {n}?", int(max(x, y) <= n)),
        ),
        (
            ("Run twice. Count the tokens of successful attempts.", a * x + b * y),
            ("Run twice. Count all tokens if either passed, zero otherwise.", total if a or b else 0),
        ),
        (
            (f"Charge the lesser of {n} and the first bill.", min(n, x)),
            (f"Charge the lesser of {n} and the second bill.", min(n, y)),
        ),
        (
            (f"Add {n} to the first bill on a miss. Total for opener?", x + n * (1 - a)),
            (f"Add {n} to the first bill on a mismatch between results. Total for opener?", x + n * (a != b)),
        ),
    ]


def quiz(a, x, b, y):
    total = x + y
    bill = x if a else total
    return [
        (
            (
                "Count only fixes delivered by a cheaper backup after a miss.",
                "Did a failed opener get rescued at a strictly lower price?",
                int(not a and b and y < x),
            ),
            (
                "Count only fixes delivered by a backup no pricier than the failed opener.",
                "Was there a rescue with the second bill no higher than the first?",
                int(not a and b and y <= x),
            ),
        ),
        (
            (
                "Stop on the first green. Give a 12 token discount on the final invoice if fixed. Negative totals are allowed.",
                "Retry failures. Subtract 12 from incurred costs if either run solves it. Net bill?",
                bill - 12 * int(a or b),
            ),
            (
                "Stop on the first green. Give a 12 token discount on the final invoice only for an immediate fix. Negative totals are allowed.",
                "Retry failures. Subtract 12 from incurred costs only if the opener solves it. Net bill?",
                bill - 12 * a,
            ),
        ),
        (
            (
                "Launch both. Did exactly one pass with combined usage below 80?",
                "Flag disagreement if the two bills together fall short of 80.",
                int(a != b and total < 80),
            ),
            (
                "Launch both. Did exactly one pass with combined usage above 80?",
                "Flag disagreement if the two bills together exceed 80.",
                int(a != b and total > 80),
            ),
        ),
        (
            (
                "Retry misses. Charge twice the backup rate. Give total spend.",
                "Double the second invoice when incurred after a failure. Include the ordinary first bill.",
                bill + (0 if a else y),
            ),
            (
                "Retry misses. Charge twice the opening rate. Give total spend.",
                "Double the first invoice. Include the ordinary retry bill only after a failure.",
                bill + x,
            ),
        ),
        (
            (
                "Both ran. Count a pass by the more expensive attempt. Prefer the opener on ties.",
                "Use the higher bill to pick the outcome. Equal bills go to the first run. Did it pass?",
                a if x >= y else b,
            ),
            (
                "Both ran. Count a pass by the cheaper attempt. Prefer the opener on ties.",
                "Use the lower bill to pick the outcome. Equal bills go to the first run. Did it pass?",
                a if x <= y else b,
            ),
        ),
        (
            (
                "Only buy a retry after a red opening run costing at most 40. Was the issue fixed?",
                "A failure gets another chance only within an inclusive first-run limit of 40. Did we finish green?",
                int(a or (x <= 40 and b)),
            ),
            (
                "Only buy a retry after a red opening run costing at least 40. Was the issue fixed?",
                "A failure gets another chance only if its bill reaches 40. Did we finish green?",
                int(a or (x >= 40 and b)),
            ),
        ),
        (
            (
                "Buy both. Pay a 7 token review fee for each green result. Fees alone?",
                "Every passing run gets a review costing 7. Count review spending.",
                7 * (a + b),
            ),
            (
                "Buy both. Pay a single 7 token review fee if any result is green. Fees alone?",
                "Review once for 7 when at least one passes. Count review spending.",
                7 * int(a or b),
            ),
        ),
        (
            (
                "Retry a miss. Count the first invoice only if the issue remains red, otherwise zero.",
                "If both attempts fail, report just the opener's bill. Return zero on any fix.",
                x if not a and not b else 0,
            ),
            (
                "Retry a miss. Count the last invoice only if the issue remains red, otherwise zero.",
                "If both attempts fail, report just the backup's bill. Return zero on any fix.",
                y if not a and not b else 0,
            ),
        ),
    ]
