# Check a retry dashboard

A dashboard can count every successful backup as a rescue. Some of those tasks had already succeeded. This small check catches that mistake before a team spends tokens on retries.

Unzip the kit. From its directory, use Python 3.12 on macOS or Linux with libseccomp. No model, account or production log is required. The first command should fail and save a synthetic SQLite database. Open it and inspect the observations table. The second should pass.

```bash
m=competition.metric_twins.effort.audit.retry_lab.check
python -m "$m" wrong.sql cost.sql --save example.sqlite
python -m "$m" rescue.sql cost.sql
```

In a checkout, generate these example files with the kit builder first. For your own dashboard, supply two single read-only SQLite queries. Each returns the agent ID and one value per agent. Each attempt belongs to one task and has a unique run ID, a binary success flag and a positive token count. Every task has at least two recorded attempts per agent. The example schema is observations(candidate, problem, draw_id, success, token_count). Map simple unquoted identifiers with the optional flag below.

```bash
python -m "$m" my_gain.sql my_cost.sql --names runs bot ticket attempt passed tokens
```

For each task, sample two different recorded runs uniformly in order. Only launch the second after a failure. Give every task equal weight, including tasks that never need a retry.

- Rescue probability is the chance of a first failure followed by a success.
- Extra tokens are the expected bill for the second attempt, zero when skipped.

The command checks both numbers on four tiny histories. They cover no rescues, different bills, unequal attempt counts and a budget boundary. Exit zero means all eight checks passed. Fail the build on any other exit. A pass covers these examples only. Keep the saved database filename fresh. This is a historical simulation and assumes the second attempt cannot learn from the first.

White Circle Halo Competition · Morgan Linton · Metric Twins
