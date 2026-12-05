# Check a coding agent’s handoff

Run with Python 3.10 or newer. In the download, open a terminal in the extracted directory.

```bash
python3 audit_receipts.py claim.json ci.json
```

The agent claims it reproduced a failure and verified the repair. Only the first claim has evidence. The passing run used edited tests. The original test was skipped. The command prints UNPROVEN and exits with code 3. Change the last result to pass and run again to see VERIFIED (0). Change it to fail to see REFUTED (1). Malformed inputs exit with 2.

Supply your own two JSON arrays in the same format. Use a trusted CI export in chronological order, with a unique ID per test observation. Include the exact build digest, test bundle digest, environment identity and fully qualified test name. Use stable identifiers that distinguish parameterizations and dependencies. The short example identifiers are placeholders. Review the requested observations independently so a missing requirement cannot disappear from the claim.

The last matching pass or fail counts. Skip, collected and cancelled events add no outcome. A contradiction takes precedence over missing evidence. This policy does not establish flake freedom, authenticate logs, judge test quality, or prove a release is safe. The tool never executes submitted code and never contacts a model. It is a separate deterministic baseline for structured workflows.

Morgan Linton · White Circle Halo Competition · private review copy
