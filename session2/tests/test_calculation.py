
import sys
import os
import math
import unittest


sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from WSUniversalLib.calculation import Calculation

class TestGetQuantityForProduct(unittest.TestCase):

    def setUp(self) -> None:
        self.calc = Calculation()





    def test_invalid_product_type_zero_returns_minus_one(self) -> None:
        result = self.calc.get_quantity_for_product(0, 1, 10, 5.0, 5.0)
        self.assertEqual(result, -1)

    def test_invalid_product_type_four_returns_minus_one(self) -> None:
        result = self.calc.get_quantity_for_product(4, 1, 10, 5.0, 5.0)
        self.assertEqual(result, -1)

    def test_invalid_product_type_negative_returns_minus_one(self) -> None:
        result = self.calc.get_quantity_for_product(-1, 1, 10, 5.0, 5.0)
        self.assertEqual(result, -1)

    def test_invalid_material_type_zero_returns_minus_one(self) -> None:
        result = self.calc.get_quantity_for_product(1, 0, 10, 5.0, 5.0)
        self.assertEqual(result, -1)

    def test_invalid_material_type_three_returns_minus_one(self) -> None:
        result = self.calc.get_quantity_for_product(1, 3, 10, 5.0, 5.0)
        self.assertEqual(result, -1)

    def test_count_zero_returns_minus_one(self) -> None:
        result = self.calc.get_quantity_for_product(1, 1, 0, 5.0, 5.0)
        self.assertEqual(result, -1)

    def test_count_negative_returns_minus_one(self) -> None:
        result = self.calc.get_quantity_for_product(1, 1, -5, 5.0, 5.0)
        self.assertEqual(result, -1)

    def test_width_zero_returns_minus_one(self) -> None:
        result = self.calc.get_quantity_for_product(1, 1, 10, 0.0, 5.0)
        self.assertEqual(result, -1)

    def test_length_zero_returns_minus_one(self) -> None:
        result = self.calc.get_quantity_for_product(1, 1, 10, 5.0, 0.0)
        self.assertEqual(result, -1)

    def test_width_negative_returns_minus_one(self) -> None:
        result = self.calc.get_quantity_for_product(2, 2, 10, -3.0, 5.0)
        self.assertEqual(result, -1)





    def test_example_from_spec_product3_material1(self) -> None:
        result = self.calc.get_quantity_for_product(3, 1, 15, 20.0, 45.0)
        self.assertEqual(result, 114148)

    def test_product_type1_material_type2_formula_correctness(self) -> None:
        result = self.calc.get_quantity_for_product(1, 2, 10, 5.0, 5.0)
        expected = math.ceil(10 * 5.0 * 5.0 * 1.1 / (1 - 0.0012))
        self.assertEqual(result, expected)

    def test_product_type2_material_type1_formula_correctness(self) -> None:
        result = self.calc.get_quantity_for_product(2, 1, 1, 10.0, 10.0)
        expected = math.ceil(1 * 10.0 * 10.0 * 2.5 / (1 - 0.003))
        self.assertEqual(result, expected)

    def test_large_count_returns_correct_ceiling(self) -> None:
        count, w, l = 1000, 100.0, 100.0
        coeff, defect = 8.43, 0.0012
        expected = math.ceil(count * w * l * coeff / (1 - defect))
        result = self.calc.get_quantity_for_product(3, 2, count, w, l)
        self.assertEqual(result, expected)

    def test_minimal_valid_values_return_positive_integer(self) -> None:
        result = self.calc.get_quantity_for_product(1, 1, 1, 0.001, 0.001)
        self.assertIsInstance(result, int)
        self.assertGreater(result, 0)

if __name__ == '__main__':
    unittest.main()
