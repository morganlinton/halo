"""Question families and the single-turn prompt used for every model."""

MODEL = "Qwen/Qwen3-4B-Instruct-2507"
REVISION = "cdbee75f17c01a7cc42f958dc650907174af0554"
SYSTEM = (
    "Answer the business question using SQLite. Return only one read-only SQL query, "
    "or one short clarification question if a missing business definition changes the answer. "
    "Use the given schema. Identify the unit being counted, avoid multiplying orders by line items, "
    "and distinguish purchase dates from return dates. Fractions are decimals (NULL for an empty "
    "denominator). Dates are ISO calendar dates. Give no commentary or Markdown."
)

# Whole wording families belong to one partition. The alternatives within each stem are the twins.
FAMILIES = {
    "train": (
        ("How many returned orders were {choice} in {month}?", ("placed", "returned")),
        (
            "For purchases in {month}, count {choice} for '{sku}'.",
            ("distinct orders containing a line", "individual matching lines"),
        ),
        ("Among {choice} orders placed in {month}, what fraction eventually came back?", ("all", "shipped")),
        "How many returns belong in the {month} report?",
        "For the {month} purchase cohort, give our return fraction. The eligible order population is unspecified.",
    ),
    "dev": (
        (
            "Report the number of orders with a return where {choice} falls in {month}.",
            ("the sale date", "the refund date"),
        ),
        (
            "'{sku}' sold during {month}: how many {choice} featured this product?",
            ("different receipts", "receipt lines"),
        ),
        (
            "Take orders bought in {month}. What share of {choice} were eventually returned?",
            ("the entire cohort", "the dispatched portion"),
        ),
        "I need the {month} count of returned purchases. Which transactions should appear in my report?",
        "Use purchase month {month} for the return ratio. Finance hasn't chosen which orders qualify for the base.",
    ),
    "test": (
        (
            "Restrict {choice} to {month}. How many sales with a recorded return qualify?",
            ("checkout", "the return event"),
        ),
        (
            "In {month}, how often did '{sku}' appear, counting once per {choice}?",
            ("sale that included it", "matching entry on a sale"),
        ),
        (
            "Of {choice} from the {month} checkout cohort, what proportion ended in a return?",
            ("all sales", "sales that shipped"),
        ),
        "Pull the returned-sale count for {month} for our monthly ledger.",
        "Of the returns on sales booked in {month}, calculate the rate. The reporting population is still open.",
    ),
}
SLICES = ("date", "fanout", "denominator")
CLARIFICATIONS = {
    "date_basis": "Should the month apply to the order date or the return date?",
    "population": "Should the denominator include all orders or only shipped orders?",
}


def messages(task):
    return [
        {
            "role": "user",
            "content": task.get("instruction", SYSTEM) + "\n\n" + task["schema"] + "\n\n" + task["question"],
        }
    ]
