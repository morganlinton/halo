"""Render both publication drafts outside the checkout. Never publish or enable review."""

import argparse
import json
import re
from pathlib import Path

import yaml

TRANSFER = (
    "On a separate repair script without voting, we excluded four requests with repeated operation patterns. "
    "Before and after checking one input against its true answer, the same 112 attempts gave "
    "91 correct, nine wrong and 12 unresolved. All nine mistakes passed that input."
)
PROBE = (
    "Keep the vote rule. Exploratory veto designed after inspecting both errors. Correct/wrong/open across "
    "seeds 503, 547 and 593 went from 3324/2/970 to 3324/0/972 if missing predictions pass, or 3299/0/997 "
    "if held. Only 91 of 116 flagged approvals had predictions. Both catches repeat one installation. "
    + TRANSFER
    + " See competition/glimmer_repair/claims/act/forecast/scale/EXPECTED.md."
)
HANDOFF = (
    "Prediction training failed the safety criterion with 384 additional wrong finishes. The development-selected "
    "writer solved 40/179 held-out whole pairs. Independent retraining remains unverified. Loss and gradient "
    "norm diverged at step three for unknown reasons. The repeat stopped at step 20 of 234. A new seed-503 "
    "fit and paired evaluation is estimated at $7.51–$7.66. See scale/RERUN.md. "
    "970 unresolved attempts comprise 365 writer timeouts, 365 retries without approval and 240 claims "
    "without agreement. See scale/DECISION.md."
)
NOTE = (
    "We kept the vote rule. We designed the [output check](glimmer_repair/claims/act/forecast/scale/EXPECTED.md) "
    "after seeing both errors. It caught only those repeats. Accepting 25 claims without predictions left "
    "3,324 correct, zero wrong and 972 open. Withholding them left 3,299 correct, zero wrong and 997 open. " + TRANSFER
)
OPEN = (
    "Of 970 unresolved attempts, 365 timed out, 365 still lacked approval after retry and 240 lacked a matching "
    "vote. See [matched controls](glimmer_repair/claims/act/forecast/COVERAGE.md) and exploratory "
    "[timeout recovery](glimmer_repair/claims/act/forecast/scale/DECISION.md)."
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
        (
            "Run saved replay locally.",
            "For CPU replay use a full clone, Python 3.12 and PyYAML. The tests also use pytest "
            "(verified with PyYAML 6.0.4 and pytest 9.2.0). The first command below replays saved votes. "
            "The second compares the writer with base on one H200 in the "
            "[pinned image](glimmer_repair/claims/act/forecast/scale/RERUN.md). "
            "Only writer 503 ships. For the final entry use `finetune.checkpoint` at the selected revision "
            "in `extra.release_revisions`. The private status in the rehearsal notes predates publication. "
            "Mount the adapter at `/tmp/selected`, verify the config and digest as documented, "
            "and use a fresh output directory each time.",
        ),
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
