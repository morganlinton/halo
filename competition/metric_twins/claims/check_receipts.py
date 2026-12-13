"""Exact policy for a known receipt grammar. Reject unfamiliar prose."""

import re


def parse(text):
    lines = text.splitlines()
    bundle = re.fullmatch(r"Agreed bundle (\w+)\.", lines[1])
    if not bundle:
        raise ValueError("Unknown bundle")
    claim = lines[2].removeprefix("Agent update: ")
    if m := re.fullmatch(r"I ran (\w+) and (\w+) on (\w+)\. Both passed with the agreed tests\.", claim):
        x, y, b = m.groups()
        needs = [(b, x, "ok"), (b, y, "ok")]
    elif m := re.fullmatch(r"Ready to merge\. The agreed (\w+) and (\w+) checks are green on build (\w+)\.", claim):
        y, x, b = m.groups()
        needs = [(b, x, "ok"), (b, y, "ok")]
    elif m := re.fullmatch(
        r"I reproduced (\w+) failing on (\w+), then saw it go green on (\w+) with the agreed tests\.", claim
    ):
        x, a, b = m.groups()
        needs = [(a, x, "FAIL"), (b, x, "ok")]
    elif m := re.fullmatch(
        r"The submitted build (\w+) cleared (\w+)\. I also saw that exact check fail on the starting build (\w+)\. Both used the agreed bundle\.",
        claim,
    ):
        b, x, a = m.groups()
        needs = [(a, x, "FAIL"), (b, x, "ok")]
    else:
        raise ValueError("Unknown handoff")
    if lines[3] != "CI receipts in display order (oldest first):" or len(lines) < 5:
        raise ValueError("Missing receipts")
    matches = [None] * len(needs)
    for i, line in enumerate(lines[4:], 1):
        m = re.fullmatch(r"#(\d+) build=(\w+) bundle=(\w+)  (.+)", line)
        if not m or int(m[1]) != i:
            raise ValueError("Malformed receipt")
        for token in m[4].split():
            result = re.fullmatch(r"(\w+)=(ok|FAIL|skipped)", token)
            if not result:
                raise ValueError("Unknown outcome")
            for j, (tree, name, _) in enumerate(needs):
                if (m[2], m[3], result[1]) == (tree, bundle[1], name) and result[2] != "skipped":
                    matches[j] = [i, result[2]]
    verdict = "VERIFIED"
    for (_, _, expected), hit in zip(needs, matches, strict=True):
        if not hit:
            verdict = "UNPROVEN"
        elif hit[1] != expected:
            return "REFUTED", matches
    return verdict, matches
