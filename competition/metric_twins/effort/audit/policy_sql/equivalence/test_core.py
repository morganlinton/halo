import itertools
import random
import unittest

from .core import REPEAT, compare, distinguish

SWITCH = "switch_draws"


class Equivalence(unittest.TestCase):
    def test_symmetric_and_mixed(self):
        a = "SELECT (1-ok1)*ok2 FROM repeat_draws"
        b = "SELECT ok1*(1-ok2) FROM repeat_draws"
        self.assertTrue(compare([1, 2], a, b)["equal_in_exact_average"])
        self.assertFalse(
            compare([1, 2], a.replace(REPEAT, SWITCH), b.replace(REPEAT, SWITCH))["equal_in_exact_average"]
        )
        self.assertTrue(
            compare([1, 2], "SELECT 2*cost1 FROM switch_draws", "SELECT cost1+cost2 FROM repeat_draws")[
                "equal_in_exact_average"
            ]
        )
        result = compare([1, 2], "SELECT ok1 FROM switch_draws", "SELECT ok1*ok2 FROM repeat_draws")
        self.assertNotEqual(result["witness"]["left"], result["witness"]["right"])

    def test_scope_and_rejection(self):
        a = "SELECT cost1>100 FROM repeat_draws"
        b = "SELECT 0 FROM repeat_draws"
        self.assertTrue(compare([1, 100], a, b)["equal_in_exact_average"])
        self.assertFalse(compare([1, 100, 101], a, b)["equal_in_exact_average"])
        for bad in ("1/0", "0.25", "max(cost1)", "load_extension(1)"):
            with self.assertRaises(ValueError):
                compare([1], "SELECT " + bad + " FROM repeat_draws", b)

    def test_identities_agree_with_exhaustive_small_histories(self):
        rng = random.Random(41)
        types = [0, 1]
        histories = [v for n in (2, 3, 4) for v in itertools.combinations_with_replacement(types, n)]

        def total(pair, a, b):
            mode, f = pair
            draws = list(itertools.permutations(a, 2) if mode == REPEAT else itertools.product(a, b))
            return sum(f[v] for v in draws) / len(draws)

        for m, n in itertools.product((REPEAT, SWITCH), repeat=2):
            for _ in range(500):

                def table():
                    return {k: rng.randrange(2) for k in itertools.product(types, repeat=2)}

                left, right = (m, table()), (n, table())
                expected = all(
                    total(left, a, b) == total(right, a, b) for a, b in itertools.product(histories, repeat=2)
                )
                self.assertEqual(distinguish(types, left, right) is None, expected)
