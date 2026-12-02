import unittest

from solution import rectangle_area


class RectangleAreaTests(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(rectangle_area(5, 3), 15)

    def test_float_sides(self):
        self.assertAlmostEqual(rectangle_area(2.5, 4.2), 10.5)

    def test_square(self):
        self.assertEqual(rectangle_area(7, 7), 49)

    def test_zero_side(self):
        with self.assertRaises(ValueError):
            rectangle_area(0, 5)

    def test_negative_side(self):
        with self.assertRaises(ValueError):
            rectangle_area(4, -2)

    # Творческое задание: стороны должны быть числами
    def test_not_number(self):
        with self.assertRaises(TypeError):
            rectangle_area("5", 3)

    def test_bool_not_allowed(self):
        with self.assertRaises(TypeError):
            rectangle_area(True, 3)


if __name__ == "__main__":
    unittest.main()
