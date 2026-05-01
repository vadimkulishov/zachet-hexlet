"""Модуль расчёта количества сырья с учётом возможного брака материала."""

import math


class Calculation:
    """Расчёт необходимого количества сырья для производства продукции."""

    # Коэффициенты типов продукции
    _PRODUCT_COEFFICIENTS: dict[int, float] = {
        1: 1.1,
        2: 2.5,
        3: 8.43,
    }

    # Процент брака по типу материала (в долях, не в процентах)
    _MATERIAL_DEFECT_RATES: dict[int, float] = {
        1: 0.003,   # 0.3%
        2: 0.0012,  # 0.12%
    }

    def get_quantity_for_product(
        self,
        product_type: int,
        material_type: int,
        count: int,
        width: float,
        length: float,
    ) -> int:
        """
        Рассчитывает целое количество сырья для производства заданного
        числа единиц продукции с учётом возможного брака материала.

        :param product_type: Идентификатор типа продукции (1, 2 или 3).
        :param material_type: Идентификатор типа материала (1 или 2).
        :param count: Количество единиц продукции для производства.
        :param width: Ширина единицы продукции.
        :param length: Длина единицы продукции.
        :return: Необходимое количество сырья или -1 при недопустимых параметрах.
        """
        if product_type not in self._PRODUCT_COEFFICIENTS:
            return -1
        if material_type not in self._MATERIAL_DEFECT_RATES:
            return -1
        if count <= 0 or width <= 0 or length <= 0:
            return -1

        coefficient = self._PRODUCT_COEFFICIENTS[product_type]
        defect_rate = self._MATERIAL_DEFECT_RATES[material_type]

        # Качественное сырьё (без учёта брака)
        quality_quantity = count * width * length * coefficient

        # С учётом брака: делим на долю качественного материала
        total_quantity = quality_quantity / (1.0 - defect_rate)

        return math.ceil(total_quantity)
