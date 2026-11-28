
import unittest

from solver import solve_lp


class TestLPSolver(unittest.TestCase):

    # Test 1: Maximization
    def test_maximization(self):
        result = solve_lp(
            (3, 2),
            [
                (1, 1, "<=", 4),
                (1, 0, "<=", 2),
                (0, 1, "<=", 3)
            ],
            "Maximize"
        )

        self.assertEqual(result["status"], "Optimal")
        self.assertAlmostEqual(result["x"], 2.0)
        self.assertAlmostEqual(result["y"], 2.0)
        self.assertAlmostEqual(result["z"], 10.0)

    # Test 2: Minimization
    def test_minimization(self):
        result = solve_lp(
            (3, 2),
            [(1, 1, ">=", 4)],
            "Minimize"
        )

        self.assertEqual(result["status"], "Optimal")
        self.assertAlmostEqual(result["x"], 0.0)
        self.assertAlmostEqual(result["y"], 4.0)
        self.assertAlmostEqual(result["z"], 8.0)

    # Test 3: Infeasible problem
    def test_infeasible(self):
        result = solve_lp(
            (3, 2),
            [
                (1, 0, "<=", 1),
                (1, 0, ">=", 3)
            ],
            "Maximize"
        )

        self.assertEqual(result["status"], "Infeasible")

    # Test 4: Unbounded problem
    def test_unbounded(self):
        result = solve_lp(
            (3, 2),
            [(1, 1, ">=", 1)],
            "Maximize"
        )

        self.assertEqual(result["status"], "Unbounded")

    # Test 5: Equality constraint
    def test_equality(self):
        result = solve_lp(
            (3, 2),
            [
                (1, 1, "=", 4),
                (1, 0, "<=", 2)
            ],
            "Maximize"
        )

        self.assertEqual(result["status"], "Optimal")
        self.assertAlmostEqual(result["x"], 2.0)
        self.assertAlmostEqual(result["y"], 2.0)
        self.assertAlmostEqual(result["z"], 10.0)


if __name__ == "__main__":
    unittest.main()
