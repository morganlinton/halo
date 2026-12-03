import tempfile
import unittest
from pathlib import Path

from ...generate import dump_rows
from ..grade import rows
from .probe import CONCENTRATED, SPREAD, build, grade, value
from .replay import decision


class Decisions(unittest.TestCase):
    def test_same_totals_opposite_coverage(self):
        for n in (0, 1):
            self.assertEqual(sum(int(s[n]) for s in SPREAD), sum(int(s[n]) for s in CONCENTRATED))
        self.assertEqual(value(SPREAD, 0), value(CONCENTRATED, 0))
        self.assertEqual((value(SPREAD, 1), value(CONCENTRATED, 1)), (1, 0.5))
        self.assertEqual((value(SPREAD, 3), value(CONCENTRATED, 3)), (0, 0.5))

    def test_rank_is_distinct_from_exact_value(self):
        gold = [["Finch", "low", 0.4], ["Finch", "high", 0.6]]
        tie = [["Finch", "low", 1], ["Finch", "high", 1]]
        self.assertEqual(decision({"columns": 3, "rows": tie}, gold), "false_tie")
        self.assertEqual(decision({"columns": 3, "rows": gold}, tie), "missed_tie")
        self.assertEqual(decision({"columns": 3, "rows": gold[:1]}, gold), "unusable")

    def test_reference_and_collapsed_flags(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "probe"
            build(root)
            tasks = rows(root / "tasks.jsonl")
            path = root / "answers.jsonl"
            dump_rows(path, [{"id": t["id"], "output": t["sql"]} for t in tasks])
            self.assertEqual(sum(grade(root, path)["both_wordings"].values()), 6)
            bad = "SELECT setting, ROUND(AVG(passed),4) FROM trials GROUP BY setting"
            dump_rows(path, [{"id": t["id"], "output": bad} for t in tasks])
            self.assertEqual(sum(grade(root, path)["both_wordings"].values()), 0)

    def test_winner_reverses_with_retries(self):
        from ..workflows import TOPICS, oracle  # noqa: PLC0415
        from .replay import CASES, history, winners  # noqa: PLC0415

        for case, expected in (("aligned", "high"), ("reversal", "low")):
            events = history("repo", CASES[case])
            self.assertEqual(winners(oracle(events, "repo", TOPICS.index("rate"), 0)), {expected})
            self.assertEqual(winners(oracle(events, "repo", TOPICS.index("rate"), 1)), {"high"})

    def test_control_keeps_position_and_breaks_pairs(self):
        from ...questions import messages  # noqa: PLC0415
        from ..workflows import TOPICS  # noqa: PLC0415
        from .control import shuffle  # noqa: PLC0415

        tasks, chats = [], []
        for topic in TOPICS:
            turns = []
            for side in ("a", "b"):
                task = {
                    "id": topic + side,
                    "topic": topic,
                    "pair": topic,
                    "group": "g",
                    "schema": "s",
                    "question": topic + side,
                }
                tasks.append(task)
                turns.extend([{"role": "system"}, *messages(task), {"role": "assistant", "content": topic + side}])
            chats.append({"messages": turns})
        changed = shuffle(tasks, chats)
        self.assertCountEqual([c["messages"][3:] for c in chats], [c["messages"][3:] for c in changed])
        for old, new in zip(chats, changed, strict=True):
            self.assertEqual(old["messages"][:3], new["messages"][:3])
            self.assertNotEqual(old["messages"][3:], new["messages"][3:])

    def test_observed_pairs_match_direct_enumeration(self):
        from fractions import Fraction  # noqa: PLC0415
        from itertools import combinations  # noqa: PLC0415

        from .context import probabilities  # noqa: PLC0415

        for bits in ([1, 0], [1, 1, 0, 0, 0], [1, 1], [0, 0]):
            pairs = list(combinations(bits, 2))
            expected = tuple(Fraction(sum(map(f, pairs)), len(pairs)) for f in (any, all))
            self.assertEqual(probabilities(bits), expected)
