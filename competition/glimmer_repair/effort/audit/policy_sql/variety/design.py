"""Replace repeated formulas with combinations of an event, a payment and a threshold."""

from ..language import Schema

LAYOUT = Schema("pipeline", "executor", "change_id", "trace_id", "landed", "debit")


def lessons(i):
    n = [1200, 2400, 4800, 9600, 19200, 38400][i]
    gates = [
        ("the first run fails", "(1-ok1)", lambda a, b, x, y: not a),
        ("the first run succeeds", "ok1", lambda a, b, x, y: a),
        ("the opening bill exceeds " + str(n), f"(cost1>{n})", lambda a, b, x, y: x > n),
        ("the opening bill is at most " + str(n), f"(cost1<={n})", lambda a, b, x, y: x <= n),
        (
            "the first run fails and costs less than " + str(n),
            f"((1-ok1)*(cost1<{n}))",
            lambda a, b, x, y: not a and x < n,
        ),
        ("the first run passes and costs at least " + str(n), f"(ok1*(cost1>={n}))", lambda a, b, x, y: a and x >= n),
    ]
    text, g, f = gates[i]
    yield (
        f"Launch the backup only if {text}. Include both incurred bills.",
        f"cost1+{g}*cost2",
        lambda a, b, x, y: x + (y if f(a, b, x, y) else 0),
    )
    yield (
        f"Launch the backup only if {text}. Count its bill alone.",
        f"{g}*cost2",
        lambda a, b, x, y: y if f(a, b, x, y) else 0,
    )
    yield (
        f"What fraction meet this condition and then pass on backup: {text}?",
        f"{g}*ok2",
        lambda a, b, x, y: f(a, b, x, y) and b,
    )
    yield (
        f"What fraction meet this condition and then fail on backup: {text}?",
        f"{g}*(1-ok2)",
        lambda a, b, x, y: f(a, b, x, y) and not b,
    )
    yield (
        f"Charge the opening bill. If {text}, also pay a flat {n} instead of a backup bill. Total?",
        f"cost1+{n}*{g}",
        lambda a, b, x, y: x + (n if f(a, b, x, y) else 0),
    )
    yield (
        f"If {text}, run backup and pay double its token bill. Include the opening bill.",
        f"cost1+2*{g}*cost2",
        lambda a, b, x, y: x + (2 * y if f(a, b, x, y) else 0),
    )
    yield (
        f"If {text}, run backup. Pay {n} per backup win and subtract incurred bills. Net?",
        f"{g}*({n}*ok2-cost2)-cost1",
        lambda a, b, x, y: (n * b - y if f(a, b, x, y) else 0) - x,
    )
    yield (
        f"If {text}, run backup. What fraction incur bills totaling more than {n}?",
        f"((cost1+{g}*cost2)>{n})",
        lambda a, b, x, y: (x + (y if f(a, b, x, y) else 0)) > n,
    )
    yield (
        f"Run both. Chance at least one passes and the combined bill is under {n}?",
        f"(ok1 OR ok2)*(cost1+cost2<{n})",
        lambda a, b, x, y: (a or b) and x + y < n,
    )
    yield (
        f"Run both. Chance exactly one passes and the combined bill reaches {n}?",
        f"(ok1<>ok2)*(cost1+cost2>={n})",
        lambda a, b, x, y: a != b and x + y >= n,
    )
    yield (
        f"Run both. Charge only the portion of their total bill above {n}. How much?",
        f"CASE WHEN cost1+cost2>{n} THEN cost1+cost2-{n} ELSE 0 END",
        lambda a, b, x, y: max(0, x + y - n),
    )
    yield (
        f"Cap the opening charge at {n}. How much do we pay for the opener?",
        f"CASE WHEN cost1>{n} THEN {n} ELSE cost1 END",
        lambda a, b, x, y: min(x, n),
    )
    yield (
        f"Run both. Pay {n} if either wins. Subtract both bills. Net?",
        f"{n}*(ok1 OR ok2)-cost1-cost2",
        lambda a, b, x, y: (n if a or b else 0) - x - y,
    )
    yield (
        f"Run both. Pay {n} for each failure as a penalty on top of the two bills. Total?",
        f"cost1+cost2+{n}*(2-ok1-ok2)",
        lambda a, b, x, y: x + y + n * sum(not z for z in (a, b)),
    )
    yield (
        f"How often does backup pass while costing at least {n} less than the opener?",
        f"ok2*(cost1-cost2>={n})",
        lambda a, b, x, y: b and y <= x - n,
    )
    yield (
        f"Run both. If the opener costs above {n}, use the backup outcome instead. Success probability?",
        f"CASE WHEN cost1>{n} THEN ok2 ELSE ok1 END",
        lambda a, b, x, y: b if x > n else a,
    )


QUIZ = [
    (
        "Retry a miss. Charge a 90 token review fee for each run that passes. Include all used tokens. Total?",
        "Stop on success. On top of actual usage add 90 for every successful run. What do we pay?",
        "cost1+(1-ok1)*cost2+90*(ok1 OR ok2)",
    ),
    (
        "Retry a miss. Charge a 90 token review fee for each run that fails. Include all used tokens. Total?",
        "Stop on success. On top of actual usage add 90 for every failed run. What do we pay?",
        "cost1+(1-ok1)*cost2+90*(1-ok1)*(2-ok2)",
    ),
    (
        "After a miss we try again. Cap the second charge at 870. What is the complete bill?",
        "The first attempt is full price. Buy a second only after failure, paying at most 870 for it. Total?",
        "cost1+(1-ok1)*(CASE WHEN cost2>870 THEN 870 ELSE cost2 END)",
    ),
    (
        "After a miss we try again. Set a floor of 870 on the second charge. What is the complete bill?",
        "The first attempt is full price. Buy a second only after failure, paying at least 870 for it. Total?",
        "cost1+(1-ok1)*(CASE WHEN cost2<870 THEN 870 ELSE cost2 END)",
    ),
    (
        "Run both. How often does the backup fix an opening miss for strictly less than half the opening cost?",
        "Count a rescue only when twice the backup bill is below the first bill. What share of incoming tickets qualifies?",
        "(1-ok1)*ok2*(2*cost2<cost1)",
    ),
    (
        "Run both. How often does the backup fix an opening miss for at most half the opening cost?",
        "Count a rescue only when twice the backup bill is no larger than the first bill. What share of incoming tickets qualifies?",
        "(1-ok1)*ok2*(2*cost2<=cost1)",
    ),
    (
        "Run both. How often do they disagree on success while each costs at most 1740?",
        "Exactly one attempt must pass and neither bill may exceed 1740. What fraction qualify?",
        "(ok1<>ok2)*(cost1<=1740)*(cost2<=1740)",
    ),
    (
        "Run both. How often do they disagree on success while their sum costs at most 1740?",
        "Exactly one attempt must pass and combined usage may not exceed 1740. What fraction qualify?",
        "(ok1<>ok2)*(cost1+cost2<=1740)",
    ),
    (
        "Retry only misses. Pay 5100 for a first win or 1700 for a rescue. Subtract used tokens. Net?",
        "An immediate fix earns 5100. Otherwise try again for a possible 1700 on success. Deduct actual usage. What remains?",
        "5100*ok1+(1-ok1)*1700*ok2-cost1-(1-ok1)*cost2",
    ),
    (
        "Retry only misses. Pay 1700 for a first win or 5100 for a rescue. Subtract used tokens. Net?",
        "An immediate fix earns 1700. Otherwise try again for a possible 5100 on success. Deduct actual usage. What remains?",
        "1700*ok1+(1-ok1)*5100*ok2-cost1-(1-ok1)*cost2",
    ),
    (
        "Run both. If they disagree, how many tokens did the winning attempt use? Count zero for agreement.",
        "For exactly one fix record the successful run's bill. Otherwise enter zero. Average over all tickets.",
        "ok1*(1-ok2)*cost1+(1-ok1)*ok2*cost2",
    ),
    (
        "Run both. If they disagree, how many tokens did the losing attempt use? Count zero for agreement.",
        "For exactly one fix record the unsuccessful run's bill. Otherwise enter zero. Average over all tickets.",
        "ok1*(1-ok2)*cost2+(1-ok1)*ok2*cost1",
    ),
]


def ledger(first, second):
    a, x = first
    b, y = second
    attempts = [first] if a else [first, second]
    bill = sum(c for _, c in attempts)
    wins = sum(ok for ok, _ in attempts)
    rescue = not a and b
    return [
        bill + 90 * wins,
        bill + 90 * (len(attempts) - wins),
        x if a else x + min(870, y),
        x if a else x + max(870, y),
        rescue and y < x / 2,
        rescue and y <= x / 2,
        a != b and max(x, y) <= 1740,
        a != b and x + y <= 1740,
        (5100 if a else 1700 if b else 0) - bill,
        (1700 if a else 5100 if b else 0) - bill,
        (x if a else y) if a != b else 0,
        (y if a else x) if a != b else 0,
    ]
