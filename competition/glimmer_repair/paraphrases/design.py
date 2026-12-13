"""Fixed vocabulary, cases and physical layouts chosen before model evaluation."""

# Each entry asks for the item charges first and the complete receipt totals second.
TRAIN = (
    (
        "For {month}, total the line amounts billed for {item}.",
        "For {month}, total the full bills of customers on the transactions where they bought {item}.",
    ),
    (
        "Looking at {month}, how much revenue came from selling {item} themselves?",
        "Looking at {month}, how much revenue came from entire shopping baskets that included {item}?",
    ),
    (
        "In {month}, add what shoppers paid for {item}, leaving out their other goods.",
        "In {month}, add what shoppers paid for everything on trips when they purchased {item}.",
    ),
    (
        "What was the combined charge for {item} during {month}?",
        "What was the combined checkout total for sales containing {item} during {month}?",
    ),
)
FORMS = {
    "dev": (
        (
            "Our {month} display featured {item}. How much did that merchandise sell for?",
            "Our {month} display featured {item}. What did the complete receipts of its buyers come to for those visits?",
        ),
        (
            "Give me the {month} till takings attributable solely to {item}.",
            "Give me the {month} till takings attributable to purchases involving {item}, including all accompanying goods.",
        ),
        (
            "How many cents of {month} spending went toward {item}?",
            "How many cents changed hands in {month} on checkouts that rang up {item}?",
        ),
        (
            "Select the {month} slips mentioning {item}. Add up the charges for that product.",
            "Select the {month} slips mentioning {item}. Add up their receipt totals.",
        ),
    ),
    "test": (
        (
            "For {month}, what did the store earn in sales of {item} as a product?",
            "For {month}, what did the store ring up across all goods on transactions featuring {item}?",
        ),
        (
            "Pretend {item} were the only goods charged on each relevant {month} bill. What sum would the bills show?",
            "Keep every charge on any {month} bill that lists {item}. What sum do these bills show?",
        ),
        (
            "On a {month} statement for {item}, what amount goes under revenue from this merchandise?",
            "On a {month} statement for {item}, what amount goes under revenue from complete transactions carrying this merchandise?",
        ),
        (
            "In {month}, customers took {item} home. How much of their payment on those visits was for that product?",
            "In {month}, customers took {item} home. How much did they pay for their entire shopping on those visits?",
        ),
    ),
}
SPLITS = {
    "dev": (8, 2190, ("sku_ledger", "quantity_book"), ("corks", "wicks", "clasps", "lids")),
    "test": (
        16,
        2220,
        ("two_row_kinds", "packed_slips"),
        ("buckles", "rollers", "pulleys", "pegs", "rails", "casters"),
    ),
}
LAYOUTS = {
    "sku_ledger": (
        "CREATE TABLE sku(sku_id INTEGER PRIMARY KEY, caption TEXT); "
        "CREATE TABLE ledger(bill INTEGER, bill_date TEXT, sku_id INTEGER REFERENCES sku, cents INTEGER);",
        "INSERT INTO sku(caption) SELECT DISTINCT product FROM src ORDER BY product; "
        "INSERT INTO ledger SELECT ticket,day,sku_id,units*price FROM src JOIN sku ON caption=product;",
        "SELECT bill AS ticket,bill_date AS day,caption AS product,cents FROM ledger JOIN sku USING(sku_id)",
    ),
    "quantity_book": (
        "CREATE TABLE marks(mark INTEGER PRIMARY KEY, visit INTEGER, visit_date TEXT, goods TEXT, unit_cents INTEGER); "
        "CREATE TABLE units(mark INTEGER PRIMARY KEY REFERENCES marks, unit_count INTEGER);",
        "INSERT INTO marks SELECT rowid,ticket,day,product,price FROM src; INSERT INTO units SELECT rowid,units FROM src;",
        "SELECT visit AS ticket,visit_date AS day,goods AS product,unit_cents*unit_count AS cents FROM marks JOIN units USING(mark)",
    ),
    "two_row_kinds": (
        "CREATE TABLE till_log(bill_id INTEGER, sale_date TEXT, row_kind TEXT CHECK(row_kind IN ('item','bill_total')), "
        "merchandise TEXT, amount_cents INTEGER);",
        "INSERT INTO till_log SELECT ticket,day,'item',product,units*price FROM src; "
        "INSERT INTO till_log SELECT ticket,day,'bill_total',NULL,SUM(units*price) FROM src GROUP BY ticket,day;",
        "SELECT bill_id AS ticket,sale_date AS day,merchandise AS product,amount_cents AS cents FROM till_log WHERE row_kind='item'",
    ),
    "packed_slips": (
        "CREATE TABLE dated_folios(folio INTEGER PRIMARY KEY, date_paid TEXT); "
        "CREATE TABLE positions(folio INTEGER REFERENCES dated_folios, pos INTEGER, label TEXT, PRIMARY KEY(folio,pos)); "
        "CREATE TABLE amounts(folio INTEGER,pos INTEGER,charged_cents INTEGER, PRIMARY KEY(folio,pos), "
        "FOREIGN KEY(folio,pos) REFERENCES positions(folio,pos));",
        "INSERT INTO dated_folios SELECT DISTINCT ticket,day FROM src; "
        "INSERT INTO positions SELECT ticket,ROW_NUMBER() OVER(PARTITION BY ticket ORDER BY rowid),product FROM src; "
        "INSERT INTO amounts SELECT ticket,ROW_NUMBER() OVER(PARTITION BY ticket ORDER BY rowid),units*price FROM src;",
        "SELECT folio AS ticket,date_paid AS day,label AS product,charged_cents AS cents "
        "FROM dated_folios JOIN positions USING(folio) JOIN amounts USING(folio,pos)",
    ),
}
