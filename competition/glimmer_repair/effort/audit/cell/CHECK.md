# A regression check for a coding-agent dashboard

An infrastructure engineer can run this before merging a change to a dashboard query. The engineer picks the intended metric. The checker runs the query on synthetic SQLite logs and returns the first counterexample in increasing row count. No production records or model account are needed.

Try the question all six earlier adapters missed. How many issues ever passed tests and ever received approval, allowing different attempts?

```bash
m=competition.glimmer_repair.effort.audit.cell.check_sql
d=$(mktemp -d)
echo 'SELECT COUNT(DISTINCT issue_id) FROM events WHERE passed=1 AND approved=1' > "$d/dashboard.sql"
python -m "$m" together/1 "$d/dashboard.sql" --save "$d/failure.sqlite"
```

The command exits 1. The saved issue passed on one event and received approval on another. The query returns zero. The expected count is one. Replace the query and rerun.

```bash
echo 'SELECT COUNT(*) FROM (SELECT issue_id FROM events WHERE passed=1 INTERSECT SELECT issue_id FROM events WHERE approved=1)' > "$d/dashboard.sql"
python -m "$m" together/1 "$d/dashboard.sql"
```

Exit 0 means the query passed all 97 fixtures. Exit 1 means a mismatch. Query errors return 2. Any nonzero exit should fail CI. Use a new output filename each time. The saved database contains synthetic rows only.

The default table is events(issue_id, event_id, passed, approved). Each event has one group, a unique increasing integer time key and two independent binary flags A and B. Map simple identifiers with `--names runs task seq built tested`. Only this four-column layout and one scalar count are supported. Use Python 3.12 on macOS or Linux with libseccomp.

| Metric | /0 | /1 |
|---|---|---|
| together | Groups with both flags on one event | Groups with both anywhere |
| unit | Events with A | Groups with A |
| time | Groups with A initially | Groups with A at the end |
| failure | Events without A | Events in groups that never show A |
| quantifier | Groups with any A | Groups with A throughout |
| signal | Events with A | Events with B |

The suite includes an empty log, every binary assignment to one or two events with group IDs 0 or 1, and 24 seeded longer histories. It cannot prove equivalence on all inputs. It assumes the team chose the correct metric and that the synthetic histories are possible in its system.
