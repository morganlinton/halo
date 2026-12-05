"""Same policy, metadata, worked example and response budget for both SQL interfaces."""

from .language import Schema, compile_query

TRAIN = [
    Schema(t, *cols[i % 3])
    for cols in [
        [
            ("bot", "issue", "seq", "ok", "tokens"),
            ("engine", "job", "rid", "green", "spend"),
            ("worker", "ticket", "event_id", "passed", "units"),
        ]
    ]
    for i, t in enumerate("builds patches runs repairs attempts fixes".split())
]
TEST = [
    Schema("traces", "system_id", "assignment", "sample_id", "resolved", "token_bill"),
    Schema("observed", "solver", "request_id", "invocation", "accepted", "meter"),
]
ARMS = ("raw", "projection")
MODES = ("repeat_draws", "switch_draws")
LESSONS = [
    ("Chance of success on the first draw.", "ok1"),
    ("Chance of success with a second attempt after failure.", "(ok1 OR ok2)"),
    ("Total bill if we run both attempts.", "cost1+cost2"),
    ("Total bill if we stop after the first success.", "cost1+(1-ok1)*cost2"),
    ("Backup-only bill if the first fails, zero otherwise.", "(1-ok1)*cost2"),
    ("Chance of a rescue, a miss followed by a win.", "(1-ok1)*ok2"),
    ("Chance neither run succeeds.", "(1-ok1)*(1-ok2)"),
    ("Chance both runs succeed.", "ok1*ok2"),
    ("Chance the runs disagree.", "ok1<>ok2"),
    ("Cost of verifying a first win with the second run, zero after a miss.", "ok1*cost2"),
    ("Total cost if a second attempt runs only when the first bill exceeds 3000.", "cost1+(cost1>3000)*cost2"),
    ("Chance of a first pass within 3000 tokens inclusive.", "ok1*(cost1<=3000)"),
    ("Expected number of runs when we retry only failures.", "2-ok1"),
    ("Net value of one attempt if a win earns 8000 units and each token costs one.", "8000*ok1-cost1"),
    ("Total bill if the second attempt runs only when the first succeeds.", "cost1+ok1*cost2"),
    ("First attempt bill charged only on a miss, zero otherwise.", "(1-ok1)*cost1"),
]
# Two independent phrasings per metric. Adjacent entries form meaning-changing twins.
QUIZ = [
    (
        "How often does a backup turn an opening loss into a win? Include all tickets in the denominator.",
        "Credit only work saved by the backup. What share of incoming tickets earns credit?",
        "(1-ok1)*ok2",
    ),
    (
        "How often is the ticket solved by the end if a miss triggers the backup?",
        "Give the overall resolution probability when an opening win suffices and the backup can recover a miss.",
        "(ok1 OR ok2)",
    ),
    (
        "What is the total token bill if a first success cancels the backup?",
        "Pay the opener unconditionally and pay the backup only on a miss. What do we spend overall?",
        "cost1+(1-ok1)*cost2",
    ),
    (
        "What is the total token bill if a first success triggers verification and only then do we run the backup?",
        "Pay the opener unconditionally and pay the backup only on a win. What do we spend overall?",
        "cost1+ok1*cost2",
    ),
    (
        "What share of tickets see two wins if both draws run?",
        "How likely is it that both attempts independently deliver a fix?",
        "ok1*ok2",
    ),
    (
        "What share of tickets see two misses if both draws run?",
        "How likely is it that neither attempt delivers a fix?",
        "(1-ok1)*(1-ok2)",
    ),
    (
        "How many tokens go to backups launched after opening failures, per incoming ticket including zeros?",
        "Ignore the opening bill. Charge the backup only after a miss. What is the expected charge?",
        "(1-ok1)*cost2",
    ),
    (
        "How many tokens go to backups launched after opening successes, per incoming ticket including zeros?",
        "Ignore the opening bill. Charge the backup only after a win. What is the expected charge?",
        "ok1*cost2",
    ),
    (
        "Retry a miss only when the opening cost is below 75000. What is the total spend?",
        "Always pay the first bill. Add a backup bill for a miss strictly under 75000 tokens. What is the expected sum?",
        "cost1+(1-ok1)*(cost1<75000)*cost2",
    ),
    (
        "Retry a miss only when the opening cost is at most 75000. What is the total spend?",
        "Always pay the first bill. Add a backup bill for a miss at or below 75000 tokens. What is the expected sum?",
        "cost1+(1-ok1)*(cost1<=75000)*cost2",
    ),
    (
        "A resolution earns 90000 once. Each token costs one. What net value do we get if we retry failures?",
        "Pay for the opener and for a backup after a miss. Credit 90000 for a fix by either. What is credit minus tokens?",
        "90000*(ok1 OR ok2)-cost1-(1-ok1)*cost2",
    ),
    (
        "A resolution earns 90000 once. Each token costs one. What net value do we get if both run regardless?",
        "Pay for both runs. Credit 90000 once for a fix by either. What is credit minus tokens?",
        "90000*(ok1 OR ok2)-cost1-cost2",
    ),
    (
        "Run both. What fraction of tickets have a win on the cheaper draw? Break equal bills in favor of the opener.",
        "Choose the less expensive outcome, preferring the first on ties. How likely is that outcome to be good?",
        "CASE WHEN cost1<=cost2 THEN ok1 ELSE ok2 END",
    ),
    (
        "Run both. What fraction of tickets have a win on the more expensive draw? Break equal bills in favor of the opener.",
        "Choose the more expensive outcome, preferring the first on ties. How likely is that outcome to be good?",
        "CASE WHEN cost1>=cost2 THEN ok1 ELSE ok2 END",
    ),
    (
        "Retry misses. If the retry also fails, refund its tokens. What total bill remains?",
        "The opener is always charged. After a miss launch the backup and waive its fee if it fails. What is paid overall?",
        "cost1+(1-ok1)*ok2*cost2",
    ),
    (
        "Retry misses. If the retry succeeds, refund its tokens. What total bill remains?",
        "The opener is always charged. After a miss launch the backup and waive its fee if it succeeds. What is paid overall?",
        "cost1+(1-ok1)*(1-ok2)*cost2",
    ),
]


def target(schema, mode, expr, arm):
    projection = f"SELECT {expr} FROM {mode}"
    return projection if arm == "projection" else compile_query(schema, projection)


def prompt(schema, mode, q, arm, wording=0):
    relation = [
        (
            "Use a different recorded attempt by the original agent for the backup.",
            "The starter gets its own second chance. Never reuse the opening row.",
        ),
        (
            "Use a recorded attempt by the other agent for the backup.",
            "Hand the second attempt to the starter's counterpart.",
        ),
    ][MODES.index(mode)][wording]
    guide = (
        "Return one complete read-only SQLite query. Output two columns, starting agent and value. Pair rows on matching ticket and distinct run IDs. Match agents for a repeat and unequal agents for a switch. Aggregate per ticket before averaging per starter."
        if arm == "raw"
        else "Return one SQL projection: SELECT expression FROM repeat_draws or SELECT expression FROM switch_draws. Use repeat_draws for the same agent and switch_draws for the other agent. A helper pairs the rows and averages your numeric expression per ticket then per starter. Use only ok1,ok2 (binary success), cost1,cost2 (tokens), numbers, arithmetic, comparisons, boolean operators or CASE WHEN THEN ELSE END. No aliases, grouping or other clauses."
    )
    example = target(schema, "switch_draws", "cost2", "projection" if arm == "projection" else "raw")
    return f"""Return SQL only. Every ticket has at least two runs for each of two agents. Sample an opening run uniformly, then a backup run uniformly among eligible distinct rows on the same ticket. Compute the expected requested quantity for each starting agent. Weight tickets equally and do not round. A skipped charge counts as zero.
{schema.ddl()}; Agent={schema.agent}, ticket={schema.task}, unique run={schema.run}, binary success={schema.win}, positive tokens={schema.cost}.
{guide}
Worked example for a separate question. If the other agent always runs second, its mean bill alone is computed by:
{example}
Now answer this request. {relation} {q}"""


def prompts(arm):
    return [
        {
            "id": f"policy/{i}/{m}/{j}/{w}",
            "messages": [{"role": "user", "content": prompt(layout, mode, row[w], arm, w)}],
        }
        for i, layout in enumerate(TEST)
        for m, mode in enumerate(MODES)
        for j, row in enumerate(QUIZ)
        for w in (0, 1)
    ]
