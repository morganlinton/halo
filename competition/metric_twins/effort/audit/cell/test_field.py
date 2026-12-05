import unittest

from .field import grade, values
from .field_show import reversal
from .precision import within


class Field(unittest.TestCase):
    def test_ranking_and_coverage(self):
        def result(rows):
            return grade({"columns": 2, "rows": rows}, [0.75, 0.25])

        self.assertEqual(result([["B", 0.25], ["A", 0.75]]), ("correct", "same_rank"))
        self.assertEqual(result([["A", 0], ["B", 1]]), ("wrong_number", "reversal"))
        self.assertEqual(result([["A", 1], ["B", 1]]), ("wrong_number", "tie_changed"))
        self.assertEqual(result([["A", 1], ["A", 1]]), ("invalid_result", None))
        self.assertEqual(grade({"error": "query_limit"}, [0, 1]), ("execution_failure", None))

    def test_reversal_reads_labels_and_direction(self):
        example = {"expected": [3, 7], "actual": {"rows": [["B", 3], ["A", 7]]}}
        self.assertIn("query favors B. The recorded values favor A", reversal("failures-1", example))
        self.assertIn("query favors A. The recorded values favor B", reversal("weight-0", example))

    def test_precision_sensitivity(self):
        answer = {"columns": 2, "rows": [["B", 0.5], ["A", 0.3333]]}
        self.assertTrue(within(answer, [1 / 3, 0.5]))
        self.assertFalse(within(answer, [0.33336, 0.5]))
        self.assertFalse(within({"error": "invalid_sql"}, [0, 0]))

    def test_two_record_draw(self):
        self.assertEqual(values([[1, 0]])[6:10], [1, 0, 1, 0])
        self.assertEqual(values([[1, 1]])[6:10], [1, 1, 0, 1])
