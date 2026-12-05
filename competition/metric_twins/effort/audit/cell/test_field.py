import unittest

from .field import grade, values


class Field(unittest.TestCase):
    def test_ranking_and_coverage(self):
        def result(rows):
            return grade({"columns": 2, "rows": rows}, [0.75, 0.25])

        self.assertEqual(result([["B", 0.25], ["A", 0.75]]), ("correct", "same_rank"))
        self.assertEqual(result([["A", 0], ["B", 1]]), ("wrong_number", "reversal"))
        self.assertEqual(result([["A", 1], ["B", 1]]), ("wrong_number", "tie_changed"))
        self.assertEqual(result([["A", 1], ["A", 1]]), ("invalid_result", None))
        self.assertEqual(grade({"error": "query_limit"}, [0, 1]), ("execution_failure", None))

    def test_two_record_draw(self):
        self.assertEqual(values([[1, 0]])[6:10], [1, 0, 1, 0])
        self.assertEqual(values([[1, 1]])[6:10], [1, 1, 0, 1])
