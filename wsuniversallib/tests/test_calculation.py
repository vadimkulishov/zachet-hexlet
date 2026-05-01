"""
Модульные тесты для WSUniversalLib.Calculation.get_quantity_for_product().

Группа 1 — тесты низкой сложности (10 тестов):
    проверка граничных/недопустимых значений одного параметра.

Группа 2 — тесты высокой сложности (5 тестов):
    проверка корректности вычислений по спецификации с конкретными значениями.
"""

import sys
import os
import math
import unittest

# Позволяет запускать тесты как из папки проекта, так и из корня репозитория
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from WSUniversalLib.calculation import Calculation


class TestGetQuantityForProduct(unittest.TestCase):
    """Тесты метода Calculation.get_quantity_for_product()."""

    def setUp(self) -> None:
        self.calc = Calculation()

    # ------------------------------------------------------------------ #
    # Группа 1 — тесты низкой сложности                                   #
    # ------------------------------------------------------------------ #

    def test_invalid_product_type_zero_returns_minus_one(self) -> None:
        """Тип продукции 0 не существует — ожидается -1."""
        result = self.calc.get_quantity_for_product(0, 1, 10, 5.0, 5.0)
        self.assertEqual(result, -1)

    def test_invalid_product_type_four_returns_minus_one(self) -> None:
        """Тип продукции 4 не существует — ожидается -1."""
        result = self.calc.get_quantity_for_product(4, 1, 10, 5.0, 5.0)
        self.assertEqual(result, -1)

    def test_invalid_product_type_negative_returns_minus_one(self) -> None:
        """Отрицательный тип продукции не допускается — ожидается -1."""
        result = self.calc.get_quantity_for_product(-1, 1, 10, 5.0, 5.0)
        self.assertEqual(result, -1)

    def test_invalid_material_type_zero_returns_minus_one(self) -> None:
        """Тип материала 0 не существует — ожидается -1."""
        result = self.calc.get_quantity_for_product(1, 0, 10, 5.0, 5.0)
        self.assertEqual(result, -1)

    def test_invalid_material_type_three_returns_minus_one(self) -> None:
        """Тип материала 3 не существует — ожидается -1."""
        result = self.calc.get_quantity_for_product(1, 3, 10, 5.0, 5.0)
        self.assertEqual(result, -1)

    def test_count_zero_returns_minus_one(self) -> None:
        """Количество продукции = 0 недопустимо — ожидается -1."""
        result = self.calc.get_quantity_for_product(1, 1, 0, 5.0, 5.0)
        self.assertEqual(result, -1)

    def test_count_negative_returns_minus_one(self) -> None:
        """Отрицательное количество продукции недопустимо — ожидается -1."""
        result = self.calc.get_quantity_for_product(1, 1, -5, 5.0, 5.0)
        self.assertEqual(result, -1)

    def test_width_zero_returns_minus_one(self) -> None:
        """Ширина = 0 недопустима — ожидается -1."""
        result = self.calc.get_quantity_for_product(1, 1, 10, 0.0, 5.0)
        self.assertEqual(result, -1)

    def test_length_zero_returns_minus_one(self) -> None:
        """Длина = 0 недопустима — ожидается -1."""
        result = self.calc.get_quantity_for_product(1, 1, 10, 5.0, 0.0)
        self.assertEqual(result, -1)

    def test_width_negative_returns_minus_one(self) -> None:
        """Отрицательная ширина недопустима — ожидается -1."""
        result = self.calc.get_quantity_for_product(2, 2, 10, -3.0, 5.0)
        self.assertEqual(result, -1)

    # ------------------------------------------------------------------ #
    # Группа 2 — тесты высокой сложности                                  #
    # ------------------------------------------------------------------ #

    def test_example_from_spec_product3_material1(self) -> None:
        """
        Пример из спецификации: 15 ед. продукта типа 3, размер 20x45,
        материал типа 1. Ожидаемый результат — 114148.
        """
        result = self.calc.get_quantity_for_product(3, 1, 15, 20.0, 45.0)
        self.assertEqual(result, 114148)

    def test_product_type1_material_type2_formula_correctness(self) -> None:
        """
        Проверка формулы для продукта типа 1, материала типа 2.
        count=10, width=5, length=5:
        quality = 10 * 5 * 5 * 1.1 = 275
        total   = 275 / (1 - 0.0012) = 275.33... → ceil = 276
        """
        result = self.calc.get_quantity_for_product(1, 2, 10, 5.0, 5.0)
        expected = math.ceil(10 * 5.0 * 5.0 * 1.1 / (1 - 0.0012))
        self.assertEqual(result, expected)

    def test_product_type2_material_type1_formula_correctness(self) -> None:
        """
        Проверка формулы для продукта типа 2, материала типа 1.
        count=1, width=10, length=10:
        quality = 1 * 10 * 10 * 2.5 = 250
        total   = 250 / 0.997 ≈ 250.75 → ceil = 251
        """
        result = self.calc.get_quantity_for_product(2, 1, 1, 10.0, 10.0)
        expected = math.ceil(1 * 10.0 * 10.0 * 2.5 / (1 - 0.003))
        self.assertEqual(result, expected)

    def test_large_count_returns_correct_ceiling(self) -> None:
        """
        Большое количество продукции не должно вызывать ошибок и
        результат должен совпадать с ручным расчётом.
        count=1000, width=100, length=100, product_type=3, material_type=2
        """
        count, w, l = 1000, 100.0, 100.0
        coeff, defect = 8.43, 0.0012
        expected = math.ceil(count * w * l * coeff / (1 - defect))
        result = self.calc.get_quantity_for_product(3, 2, count, w, l)
        self.assertEqual(result, expected)

    def test_minimal_valid_values_return_positive_integer(self) -> None:
        """
        Минимально допустимые положительные значения должны давать
        положительный целый результат.
        """
        result = self.calc.get_quantity_for_product(1, 1, 1, 0.001, 0.001)
        self.assertIsInstance(result, int)
        self.assertGreater(result, 0)


if __name__ == '__main__':
    unittest.main()
