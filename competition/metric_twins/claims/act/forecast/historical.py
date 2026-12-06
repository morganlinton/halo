"""Verify historical comparisons against archived study summaries without rerunning inference."""

import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CLAIMS = ROOT / "claims"
EFFORT = ROOT / "effort"
AUDIT = EFFORT / "audit"
CHOICES = EFFORT / "choices"
COVERAGE = CHOICES / "coverage"


@lru_cache(maxsize=256)
def read(path):
    return json.loads(path.read_text())


def count_or_value(x):
    return len(x) if isinstance(x, list) else x


def finish(record):
    p = CLAIMS / "finish/results"

    def add(label, b, v):
        record(label, b, v)

    def metrics(prefix, b, v):
        for k in (
            "exact",
            "verdict",
            "complete",
            "false_done",
            "possible_false_done",
            "approved",
            "invalid",
            "capped",
            "inconsistent",
            "tokens",
            "approved_F",
            "approved_U",
            "flagged_F",
            "flagged_U",
        ):
            if k not in b:
                continue
            add(prefix + " " + k, count_or_value(b[k]), count_or_value(v[k]))

    for panel in ["scope", "git", "field"]:
        r = read(p / panel / "report.json")
        scores = r["scores"]
        if panel == "field":
            for name in ["previous_direct", "trained_direct", "reason_free", "reason_direct"]:
                metrics("Finish field original direct vs " + name, scores["base_direct"], scores[name])
        else:
            for k in [
                "decision_trained_direct",
                "evidence_trained_direct",
                "evidence_reason_free",
                "evidence_reason_direct",
            ]:
                base = scores[k.split("_")[0] + "_base_direct"]
                for sub in base:
                    metrics(
                        "Finish " + panel + " " + sub + " matched original direct vs " + k, base[sub], scores[k][sub]
                    )
            if panel == "git":
                metrics(
                    "Finish git original direct evidence vs structured check",
                    scores["evidence_base_direct"]["all"],
                    r["structured_check"],
                )
    for name, r in read(p / "crossover.json").items():
        for reader, v in r.items():
            b = read(p / "scope/report.json")["scores"][name.split("_")[2] + "_base_direct"]["all"]
            metrics("Finish crossover original vs " + name + " " + reader, b, v)
    for panel, r in read(p / "escalate.json").items():
        for name, v in r.items():
            if name != "always_reason":
                metrics("Finish second review " + panel + " always reason vs " + name, r["always_reason"], v)
                add(
                    "Finish second review " + panel + " long calls always vs " + name,
                    r["always_reason"]["requests"],
                    v["long_calls"],
                )
    for panel, r in read(p / "transfer.json")["panels"].items():
        for name in ("varied", "reason"):
            metrics("Finish outstanding " + panel + " original vs " + name, r["base"], r[name])
            for k in ("open_exact", "open_flagged"):
                add("Finish outstanding " + panel + " original vs " + name + " " + k, r["base"][k], r[name][k])
    g = read(p / "general/report.json")
    for name in ("decision", "evidence", "varied"):
        for domain in ("arc", "format"):
            for k in ("correct", "capped"):
                add(
                    "Finish general " + domain + " /32 original vs " + name + " " + k,
                    g["base"][domain][k],
                    g[name][domain][k],
                )
    c = read(p / "confirm/report.json")["scores"]
    for name in ("selected0", "selected1", "selected2", "73", "107"):
        for panel in ("field", "repair", "scope", "git"):
            b = c["base" + (name[-1] if name.startswith("selected") else "0")][panel]
            v = c[name][panel]
            prefix = "Finish confirmation " + panel + " original vs " + name
            metrics(prefix, b, v)
            add(prefix + " open_exact", b["open_exact"], v["open_exact"])
    totals = read(p / "summary.json")
    for name, v in totals.items():
        if name != "base":
            for k, number in v.items():
                add("Finish pooled original direct vs " + name + " " + k, totals["base"][k], number)
    for seed, data in read(p / "changes.json").items():
        for kind, cases in data["all"].items():
            for key, ids in cases.items():
                a, b = key.split("_")
                if a != b:
                    add(
                        "Finish changed approvals " + seed + " " + kind + " " + key,
                        len(ids) * int(a == "DONE"),
                        len(ids) * int(b == "DONE"),
                    )


def claims(record):
    p = CLAIMS

    def add(title, a, b):
        for k in [
            "correct",
            "complete",
            "false_approval",
            "missed_approval",
            "invalid",
            "capped",
            "tokens",
            "verdict",
            "values",
            "verdict_pairs",
            "right_verdict_wrong_values",
            "retries",
        ]:
            if k not in a and k not in b:
                continue

            def metric(r, k):
                v = r.get(k, 0)
                return len(v) if isinstance(v, list) else v

            record(title + " " + k, metric(a, k), metric(b, k))

    r = read(p / "results/report.json")
    for name, n in [("probe", 48), ("live", 36), ("red", 36), ("catch", 24)]:
        add(f"Claim development {name} /{n} original direct vs free", r[name]["direct"], r[name]["free"])
    for m in ("direct", "free"):
        add(f"Claim transfer /72 {m} original vs trained", r["original"][m], r["trained"][m])
    r = read(p / "results/controls.json")
    for k in r["base"]:
        add("Claim diagnostic /36 original vs trained " + k, r["base"][k], r["trained"][k])
    for folder, n in [("results", 40), ("transfer_results", 48)]:
        for parser, r in read(p / "witness" / folder / "routes.json").items():
            for mode in ("direct", "free", "first"):
                add(
                    f"Claim code values /{n} {parser} {mode} original vs trained",
                    r["base_" + mode],
                    r["trained_" + mode],
                )


def recovery(record):
    d = CLAIMS / "act/recover/results"

    def measures(folder, name):
        a = read(folder / (name + ".json"))
        if "slices" in a:
            s = a["slices"]
            vals = dict(
                s["all"],
                observed_repairs=0 if name.endswith("-blind") else s["needs_wrapper"]["recovered"],
                near_verified=s["near"]["verified"],
                transfer_verified=s["transfer"]["verified"],
                keep_verified=s["keep_wrapper"]["verified"],
            )
        else:
            vals = a["totals"]
        vals["broader_passes"] = read(folder / (name + "-python.json"))["additional_passes"]
        return vals

    for folder, label in [
        (d, "After pass"),
        (d / "installed", "Installation"),
        (d / "feedback", "Runtime twins"),
        (d / "unprompted", "No probe advice"),
    ]:
        base = measures(folder, "base")
        for path in sorted(folder.glob("*.jsonl")):
            if path.stem == "base":
                continue
            for k, v in sorted(measures(folder, path.stem).items()):
                record(f"{label} {path.stem} {k}", base[k], v)
    for path in sorted((d / "unprompted/transfer").glob("*.jsonl")):
        base = measures(d / "installed", "base")
        for k, v in sorted(measures(path.parent, path.stem).items()):
            record(f"Installation transfer {path.stem} {k}", base[k], v)
    for path in sorted((d / "expectation").glob("*.jsonl")):
        name = path.stem
        base = measures(path.parent, "plain-" + name.split("-")[-1])
        for k, v in sorted(measures(path.parent, name).items()):
            record(f"Prediction vs same seed plain {name} {k}", base[k], v)


def tools(record):
    root = CLAIMS / "act/evidence/results"

    def values(folder, name):
        r = read(folder / (name + ".json"))
        d = dict(r["totals"])
        for group in ("pairs", "targeted"):
            d.update({group + "_" + k: v for k, v in r.get(group, {}).items() if type(v) is int})
        return d

    for folder, study in [
        (root, "Tool comparison"),
        (root / "challenge", "Opposite requests"),
        (root / "inferred", "Opposite requests without example"),
    ]:
        for path in sorted(folder.glob("*.jsonl")):
            n = path.stem
            control = n.replace("compare-", "direct-") if n.endswith(("-blind", "-infer")) else "base"
            a = values(folder, control)
            for key, value in values(folder, n).items():
                record(f"{study} {n} vs {control} {key}", a[key], value)


def events(record):
    r = COVERAGE / "events/results"
    for label, p in [("Events", r), ("Hidden goal study", r / "hidden")]:
        runs = read(p / "scores.json")
        for name, modes in runs.items():
            for mode, v in modes.items():
                for field in ("exact", "decisions", "false_complete"):
                    record(
                        f"{label} {field}, {name}, {mode}",
                        count_or_value(runs["base"][mode][field]),
                        count_or_value(v[field]),
                    )


def independent(record):
    runs = read(COVERAGE / "events/independent/results/scores.json")
    for name, v in runs.items():
        for field, total in [
            ("exact", 48),
            ("decisions", 48),
            ("named", 384),
            ("false_complete", 96),
            ("false_missing", 96),
            ("order_disagreements", 192),
        ]:
            record(
                f"Independent {field} /{total}, {name}", count_or_value(runs["base"][field]), count_or_value(v[field])
            )


def neither(record):
    runs = read(COVERAGE / "events/independent/neither/results/scores.json")
    for name, v in runs.items():
        for field, total in [
            ("exact", 48),
            ("decisions", 48),
            ("named", 384),
            ("rejected", 96),
            ("useful_rejected", 288),
            ("false_complete", 96),
            ("false_missing", 96),
            ("order_disagreements", 192),
        ]:
            record(f"Neither {field} /{total}, {name}", count_or_value(runs["base"][field]), count_or_value(v[field]))


def retry(record):
    y = AUDIT / "prompt_check/channel"

    def compare(label, left, right, keys):
        for k in keys:
            record(label + " " + k, left[k], right[k])

    for folder, cap in [("results", 1024), ("extended", 8192)]:
        for mode, d in read(y / folder / "report.json").items():
            b, t = [d["models"][m] for m in ("base", "selected")]
            for name in b["summary"]:
                compare(
                    f"Diagnostic SQL cap {cap} {mode} {name} /32 requests /8 pairs, original vs selected",
                    b["summary"][name],
                    t["summary"][name],
                    ["correct", "wrong", "invalid", "pairs"],
                )
            compare(
                f"Diagnostic SQL cap {cap} {mode} all requests, original vs selected",
                b["generation"],
                t["generation"],
                ["tokens", "internal_turn", "found", "capped"],
            )
    for label, d in [
        ("Exploratory", read(y / "routing.json")),
        ("Prospective", read(y / "confirm/results/report.json")["summary"]),
    ]:
        for model in ("base", "selected"):
            for method, v in d[model].items():
                compare(
                    f"{label} retry /32 requests /8 pairs, always long vs {model} first {method}",
                    d["long"],
                    v,
                    ["correct", "wrong", "invalid", "pairs", "tokens"],
                )


def routing(record):
    r = read(AUDIT / "results/report.json")
    d = read(AUDIT / "results/decisions.json")
    s = read(AUDIT / "results/stress.json")
    rep = read(AUDIT / "repeat/report.json")
    sh = read(AUDIT / "control/report.json")
    for mode in ("plain", "worked", "original"):
        total = 24 if mode == "original" else 10
        for k, v in r[mode].items():
            if mode == "original" and (not k.startswith(("original-worked", "repeat-fresh"))):
                continue
            if k == "base":
                continue
            base = (
                "original-worked-base"
                if k.startswith("original-worked") and k != "original-worked-base"
                else "repeat-base"
                if k == "repeat-fresh"
                else "base"
            )
            for field in ("pairs", "singles", "runnable", "wrong"):
                record(
                    f"Audit {mode}, {field} /{(total if field == 'pairs' else 2 * total)}, {base} vs {k}",
                    r[mode][base][field],
                    v[field],
                )
    for group, values in [("original", d), ("simulated", s)]:
        for k, v in values.items():
            key = "repeat-fresh" if k == "repeat-fresh-answers" else k
            counts = v if group == "original" else v["winners"]
            pairs = r["original"][key]["pairs"] if group == "original" else len(v["pairs_all_32"])
            if k == "base":
                continue
            base = (
                "original-worked-base" if k.startswith("original-worked") and k != "original-worked-base" else "base"
            )
            b = values[base] if group == "original" else values[base]["winners"]
            for f in ("exact", "disjoint"):
                record(
                    f"Exploratory {group} winner sets {f} /{(192 if group == 'original' else 1536)}, {base} vs {key}",
                    b.get(f, 0),
                    counts.get(f, 0),
                )
            if group == "simulated":
                record(f"Simulated pairs /24, {base} vs {key}", len(values[base]["pairs_all_32"]), pairs)
    for mode in ("original", "original-worked", "plain", "worked"):
        group = rep if mode == "original-worked" else r[mode]
        base = r["original"]["original-worked-base"] if mode == "original-worked" else group["base"]
        for name, v in {
            **sh[mode],
            **({k: v for k, v in rep.items() if not k.endswith("-41")} if mode == "original-worked" else {}),
        }.items():
            for field in ("pairs", "singles", "runnable", "wrong"):
                record(f"Extended {mode}, {field}, original vs {name}", base[field], v[field])


def earlier_controls(left, add):
    """Decode the original study labels, including the older adapters reused as controls."""
    record = add
    runs = read(EFFORT / "key_results/report.json")["runs"]
    fields = read(EFFORT / "key_results/fields.json")
    for name in runs:
        if name == "base":
            continue
        for label, fn in [
            ("original", lambda n: len(runs[n]["original"]["pairs"])),
            ("alternate", lambda n: len(runs[n]["alternate"]["pairs"])),
            ("both", lambda n: len(runs[n]["robust"])),
            ("explicit cents /4", lambda n: len(runs[n]["cents"]["pairs"])),
            ("definitions original", lambda n: len(runs[n]["glossary"]["pairs"])),
            ("definitions alternate", lambda n: len(fields[n]["alternate_with_definitions"]["pairs"])),
            ("definitions both", lambda n: len(fields[n]["both_with_definitions"])),
        ]:
            record(f"Identifier study, {name}, {label}", fn("base"), fn(name))
    for k in list(left):
        if k.startswith(("vanilla-", "paired-")):
            n, metric = k.split(" ", 1)
            field = metric.split()[0]

            def val(n, field):
                n = "old-" + n if n != "base" else n
                return len(
                    runs[n]["robust"]
                    if field == "both"
                    else runs[n]["cents" if field == "explicit" else field]["pairs"]
                )

            add(k, val("base", field), val(n, field))
        if k.startswith("Coverage "):
            name = k.split()[1]
            n = k.split(", ")[1]
            v = read(COVERAGE / "results" / name / "scores.json")
            a = n.removeprefix("base-").split("-")[0]
            add(
                k,
                v["base-" + (a if a in ("direct", "witness") else "sources")]["pairs"]["decision"]["count"],
                v[n]["pairs"]["decision"]["count"],
            )
        if k.startswith("Eligibility ") and "stopped" not in k:
            v = read(COVERAGE / "eligibility/results/scores.json")
            n = k.split(", ")[1]
            field = k.split()[1].removesuffix("s") if "decisions" in k else k.split()[1]
            add(k, v["base"]["pairs"][field]["count"], v[n]["pairs"][field]["count"])
        if k.startswith("Evidence pilot "):
            name = k.split(", ")[1]
            field = k.split()[2]

            def value(n, field):
                if field == "cases":
                    return read(CHOICES / "evidence/results/original/scores.json")["runs"][n]["counts"]["robust"]
                v = read(CHOICES / "evidence/results/transfer/scores.json")[n]
                return {
                    "rotated": v["rotated"]["counts"]["robust"],
                    "words": v["words"]["counts"]["robust"],
                    "all": len(v["passed_all"]),
                    "record": v["reconciliation"]["pairs"],
                }[field]

            add(k, value("base", field), value(name, field))

    def claim(label, n):
        t = label.split()
        field = t[-1]
        if t[0] == "Finish":
            return read(CLAIMS / "finish/results/agreement.json")[n][field]
        if t[:2] == ["Retrospective", "assertion"]:
            return count_or_value(read(CLAIMS / "witness/results/consistency.json")[t[3]][t[4]][n][field])
        if t[0] == "Coding":
            root = CLAIMS / "act/results"
            if "parity" in t:
                rows = read(root / "command" / f"{n}-parity.json")
                return sum(bool(v.get(field)) for v in rows.values())
            if "retrospective" in t:
                return read(root / f"{n}-changes.json")["totals"][field]
            if "files" in t:
                return read(root / "command" / (n + ("-guard" if "guarded" in t else "") + ".json"))["totals"][field]
            row = read(root / f"{n}.json")
            return row[field] if len(t) == 3 else (row if t[2] == "repairs" else row["panels"])[t[2]][field]

    for k in list(left):
        t = k.split()
        n = t[-1]
        if t[0] == "Finish":
            add(k, claim(k, "original"), claim(k, t[-2]))
        if t[0] == "Coding" or t[:2] == ["Retrospective", "assertion"]:
            add(k, claim(k, "base"), claim(k, "trained"))
        if t[0] == "Repeated-execution":
            v = read(EFFORT / "decisions/results/scores.json")["runs"]
            add(k, v["base"]["robust"], v[n]["robust"])
        if t[0] == "Decision":
            v = read(CHOICES / "results/scores.json")
            add(k, v[n]["all"]["both_exact"], v[t[-3]]["all"]["both_exact"])
        if t[0] in ("Calculator", "Direct"):
            v = read(CHOICES / "menu-results/scores.json")

            def calc(a, v, t, n):
                if t[0] == "Direct":
                    return v[a + "-swap"]["both_correct"]
                if n == "both":
                    return v[a + "-both-wordings"]["correct_pairs"]
                return v[a + ("-menu" if n == "first" else "-alt")]["all"]["both_exact"]

            add(
                k,
                calc("strong" if t[0] == "Direct" else "base", v, t, n),
                calc(n if t[0] == "Direct" else t[-2][:-1], v, t, n),
            )
        if t[0] == "Exploratory":
            v = read(AUDIT / "consistency.json")[t[1][:-1]]
            add(k, len(v[t[-3]]["always"]), len(v["paired"]["always"]))
        if t[0] == "Linux":
            v = read(AUDIT / "results/stress-sqlite-3.45.1.json")
            add(k, v[t[-3]]["winners"]["exact"], v[n]["winners"]["exact"])
        if t[0] == "Eligibility":
            v = read(COVERAGE / "eligibility/results/scores.json")["base"]["pairs"][
                "decision" if "decisions" in t else "exact_sources"
            ]["count"]
            add(k, v, v)
    for k in list(left):
        t = k.split()
        n = t[-1]
        if t[0] == "Hypothetical":
            v = read(CHOICES / "menu-results/sensitivity.json")
            add(k, v["base"][n], v[t[-2][:-1]][n])
        if t[0] == "Retrospective":
            v = read(AUDIT / "prompt_check/channel/confirm/results/sensitivity.json")
            field = "one" if "/128" in t else "two"
            add(k, v["base"][field]["promising"]["1"], v["selected"][field]["promising"]["1"])
        if t[0] in ("ARC-Easy", "Development"):
            v = read(EFFORT / "rehearsal/report.json")["scores"]

            def val(a, v, t):
                return (
                    v[a]["arc"]["correct"]
                    if t[0] == "ARC-Easy"
                    else v[a]["sql"]["answerable_pair_accuracy"]["correct"]
                )

            add(k, val("base", v, t), val("selected" if "reloaded" in t else "retrained", v, t))
        if t[0] in ("Historical", "Original", "Clean", "Held-out"):
            v = read(EFFORT / "held_out/report.json")["runs"]
            suffix = "-repeat-" + t[5][:2] if t[0] == "Clean" and t[5][:2] != "41" else ""

            def val(a, v, t):
                if t[0] == "Original" and "wrong" in t:
                    return v[a]["failures"]["wrong_result"]
                return v[a]["answerable_single_accuracy" if t[0] == "Original" else "answerable_pair_accuracy"][
                    "correct"
                ]

            add(k, val("base" + suffix, v, t), val(n if t[0] == "Held-out" else "vanilla-41" + suffix, v, t))


def verify(points):
    historical = [r for r in points if not r["label"].startswith(("Forecast ", "Repair study "))]
    left = {r["label"]: (r["baseline"], r["value"]) for r in historical}
    if len(left) != len(historical):
        raise ValueError("Duplicate historical label")

    def record(label, baseline, value):
        if left.pop(label, None) != (baseline, value):
            raise ValueError(f"Missing or inconsistent historical comparison {label}")

    for study in (finish, claims, recovery, tools, events, independent, neither, retry, routing):
        study(record)
    earlier_controls(left, record)
    if left or len(historical) != 3848:
        raise ValueError(f"Historical inventory changed {list(left)[:3]}")
    return len(historical)
