"""Write a self-contained practice example with real fixture rows and checked answers."""

import argparse
import json
from html import escape
from pathlib import Path

from ..evaluate import reference
from ..schema_practice.explore import tables


def sample(root, out):
    tasks = [json.loads(line) for line in (root / "columns/tasks.jsonl").read_text().splitlines()[:8]][4:]
    html = [
        """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>When should a coding agent say “done”? | Practice receipts</title>
<style>body{max-width:940px;margin:40px auto;padding:0 16px;background:#f8f7ef;color:#142c32;font:18px/1.5 system-ui}
h1{font:44px Georgia}article{background:white;padding:16px;margin:15px 0;border-radius:12px;overflow:auto}
summary{cursor:pointer}strong{color:#00664e}pre{white-space:pre-wrap}table{border-collapse:collapse;font-size:15px}
td,th{padding:5px 10px;border-bottom:1px solid #ddd;text-align:right}</style>
<small>MUSE GLIMMER 30B / TRAINING EXAMPLE</small><h1>Four questions about the same receipts</h1>
<p>Each line appears in two tables. Match the line IDs, multiply the number sold by the right unit price, then decide which lines to include. The purchase number groups everything bought together. All prices in the tables are cents.</p>
<p>These are verified practice answers. Glimmer sees the table definitions and question. The evaluator uses the rows below to check its SQL.</p>"""
    ]
    for index, title in enumerate(("A store with no discounts", "A store with discounts and mixed baskets")):
        db = root / tasks[0]["fixtures"][index]
        html.append(f"<h2>{title}</h2>")
        for t in tasks:
            cents = reference(db, t["sql"])["rows"][0][0]
            wrong = reference(db, t["wrong_price_sql"])["rows"][0][0]
            html.append(
                f"<article>{escape(t['question'])}<details><summary>Reveal answer</summary><strong>${cents / 100:,.2f}</strong> · Picking the other price gives ${wrong / 100:,.2f}<pre>{escape(t['sql'])}</pre></details></article>"
            )
        for name, rows in tables(db).items():
            html.append(f"<article><b>{escape(name)}</b><table>")
            for i, row in enumerate(rows):
                tag = "th" if i == 0 else "td"
                html.append("<tr>" + "".join(f"<{tag}>{escape(str(v))}</{tag}>" for v in row) + "</tr>")
            html.append("</table></article>")
    out.write_text("\n".join(html) + "</html>")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    sample(**vars(parser.parse_args()))
