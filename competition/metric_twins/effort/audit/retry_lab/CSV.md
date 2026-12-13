# Would a counting mistake change your retry budget?

Run this check locally with Python 3.12. It needs no account, model, network or dependencies. The calculation is a hand-written reference. It does not inspect a model or certify an existing dashboard.

```bash
python audit_csv.py example.csv --budget 350
```

Finch never solves the parser task. On the cache task, four of twelve possible ordered pairs turn failure into success. Give each task an equal vote and the rescue chance is 1/6. Pool all fourteen pairs and it looks like 4/14. The additional token bill averages 75 per incoming task. At 350 tokens per extra solve, the first estimate says stop and the second says retry. Both decisions use the same equal-task bill to isolate the rate mistake. A tie means stop. The tool compares exact fractions before rounding the display.

## Bring your own attempts

Export one row per attempt with the exact header in example.csv. Use opaque identifiers. No prompts, code or credentials are needed. Include failures. Use a distinct attempt ID within each agent and task, 0 or 1 for passed, and a positive integer token count. Include at least two attempts for each observed agent and task. Use one consistent definition of a pass and cost. Make different effort settings separate agents. Replace 350 with your own token value per additional solve.

The output includes task IDs. Keep it private if those are sensitive. Each agent uses its own observed tasks. Match the task sets before comparing agents. Missing tasks, dependent trials, selective logging and changes in agent version can all distort the answer.

This replay draws two distinct attempts uniformly within each task. A failure triggers the second attempt. Rescue is the chance per incoming task that the first fails and the second passes. The extra bill includes the second attempt only on an opening failure. The calculation assumes equal task importance and interchangeable attempts. It cannot predict an agent that learns from the first attempt. If your workload weights tasks differently, specify that policy before using the numbers. A decision that stays the same can still hide a rate error.
