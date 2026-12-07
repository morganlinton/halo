"""Render both publication drafts outside the checkout. Never publish or enable review."""

import argparse
import json
import re
from pathlib import Path

import yaml

PROBE = (
    "Exploratory veto after inspecting both errors. Correct/wrong/open across seeds 503, 547 and 593 "
    "went from 3324/2/970 to 3324/0/972 if missing predictions pass, or 3299/0/997 if held. "
    "91 of 116 flagged approvals had predictions. Both catches repeat one installation. "
    "Excluding four transfer requests with repeated operation patterns leaves 91/9/12 on 112 scripted attempts, even with perfect probe answers. See scale/EXPECTED.md."
)
HANDOFF = (
    "970 unresolved attempts comprise 365 writer timeouts, 365 retries without approval and 240 claims "
    "without agreement. A new seed-503 fit through step 234 plus paired evaluation is estimated at "
    "$7.51–$7.66. See scale/RERUN.md and scale/DECISION.md."
)
NOTE = (
    "We kept the vote rule. A [retrospective output check](metric_twins/claims/act/forecast/scale/EXPECTED.md) "
    "caught both repeats. Allowing missing predictions left 3,324 correct, zero wrong and 972 open. "
    "Withholding those claims left 3,299 correct, zero wrong and 997 open. Even perfect answers on one input "
    "missed all nine errors in 112 scripted transfer attempts after excluding repeated operation patterns."
)
OPEN = (
    "Of 970 unresolved attempts, 365 timed out, 365 still lacked approval after retry and 240 lacked a matching "
    "vote. See [matched controls](metric_twins/claims/act/forecast/COVERAGE.md) and exploratory "
    "[timeout recovery](metric_twins/claims/act/forecast/scale/DECISION.md)."
)
REFIT = (
    "**Full retraining remains unverified.** Three evaluations reproduced saved actions. Loss and gradient norm "
    "diverged at step three of an independent fit that stopped at step 20 of 234. The cause is unknown. "
    "Finish a new seed-503 fit and score those weights against base (estimated $7.51–$7.66)."
)


def compact(match):
    # Preserve measurement order and comments while reserving history space for public URLs.
    rows = [
        line[4:].replace(", baseline:", ",baseline:").replace(", value:", ",value:")
        for line in match.group().splitlines()
    ]
    return "".join("    " + ",".join(rows[i : i + 6]) + ",\n" for i in range(0, len(rows), 6))


def render(entry, output):
    brief = (entry / "SUBMISSION.md").read_text()
    raw = (entry / "submission.yaml").read_text()
    expected = yaml.safe_load(raw)
    if expected["final_review"] or "probe_check" in expected["extra"]:
        raise ValueError("Use the private pre-release source only")
    additions = {"probe_check": PROBE, "handoffs_and_refit": HANDOFF}
    expected["extra"].update(additions)
    raw = raw.replace("extra: {", "extra: " + json.dumps(additions, ensure_ascii=False)[:-1] + ", ", 1)
    rows = list(re.finditer(r"(?m)^  - \{label: .*\}\n", raw))
    start, end = rows[0].start(), rows[-1].end()
    table = re.sub(r"(?m)(?:^  - \{label: .*\}\n)+", compact, raw[start:end])
    raw = raw[:start] + "    [\n" + table + "    ]\n" + raw[end:]
    if json.dumps(yaml.safe_load(raw), sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise ValueError("Manifest changed beyond the two disclosures")
    for prefix, replacement in (
        ("## What post-training contributed", NOTE + "\n\n## What post-training contributed"),
        ("The strongest use of trained predictions", OPEN),
        ("**Full retraining remains unverified.", REFIT),
    ):
        (line,) = [x for x in brief.splitlines() if x.startswith(prefix)]
        brief = brief.replace(line, replacement, 1)
    output.mkdir(parents=True, exist_ok=False)
    (output / "SUBMISSION.md").write_text(brief)
    (output / "submission.yaml").write_text(raw)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("new_directory", type=Path)
    render(Path("competition"), parser.parse_args().new_directory)
