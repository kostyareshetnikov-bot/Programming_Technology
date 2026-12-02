import unittest

from solution import calculate


class CalculatorTests(unittest.TestCase):
    def test_add(self):
        self.assertEqual(calculate(2, "+", 3), 5)

    def test_subtract(self):
        self.assertEqual(calculate(10, "-", 4), 6)

    def test_subtract_negative_result(self):
        self.assertEqual(calculate(3, "-", 8), -5)

    def test_multiply_by_zero(self):
        self.assertEqual(calculate(7, "*", 0), 0)

    def test_divide(self):
        self.assertAlmostEqual(calculate(1, "/", 3), 0.3333333, places=6)

    def test_divide_by_zero(self):
        with self.assertRaises(ValueError):
            calculate(5, "/", 0)

    def test_unknown_operation(self):
        with self.assertRaises(ValueError):
            calculate(5, "%", 2)

    # Творческое задание: операция возведения в степень
    def test_power(self):
        self.assertEqual(calculate(2, "**", 10), 1024)

    def test_power_zero(self):
        self.assertEqual(calculate(5, "**", 0), 1)


if __name__ == "__main__":
    unittest.main()
