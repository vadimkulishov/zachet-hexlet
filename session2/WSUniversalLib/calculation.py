
import math

class Calculation:


    _PRODUCT_COEFFICIENTS: dict[int, float] = {
        1: 1.1,
        2: 2.5,
        3: 8.43,
    }


    _MATERIAL_DEFECT_RATES: dict[int, float] = {
        1: 0.003,
        2: 0.0012,
    }

    def get_quantity_for_product(
        self,
        product_type: int,
        material_type: int,
        count: int,
        width: float,
        length: float,
    ) -> int:
        if product_type not in self._PRODUCT_COEFFICIENTS:
            return -1
        if material_type not in self._MATERIAL_DEFECT_RATES:
            return -1
        if count <= 0 or width <= 0 or length <= 0:
            return -1

        coefficient = self._PRODUCT_COEFFICIENTS[product_type]
        defect_rate = self._MATERIAL_DEFECT_RATES[material_type]


        quality_quantity = count * width * length * coefficient


        total_quantity = quality_quantity / (1.0 - defect_rate)

        return math.ceil(total_quantity)
