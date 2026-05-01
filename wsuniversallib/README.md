# WSUniversalLib

Библиотека расчёта необходимого количества сырья для производства продукции компании «Большая пачка».

## Использование

```python
from WSUniversalLib import Calculation

calc = Calculation()
quantity = calc.get_quantity_for_product(
    product_type=3,
    material_type=1,
    count=15,
    width=20.0,
    length=45.0,
)
print(quantity)  # 114148
```

### Параметры метода `get_quantity_for_product`

| Параметр | Тип | Описание |
|---|---|---|
| `product_type` | `int` | Тип продукции: 1, 2 или 3 |
| `material_type` | `int` | Тип материала: 1 или 2 |
| `count` | `int` | Количество единиц продукции |
| `width` | `float` | Ширина единицы продукции |
| `length` | `float` | Длина единицы продукции |

**Возвращает:** целое количество сырья или **-1** при недопустимых параметрах.

### Коэффициенты

| Тип продукции | Коэффициент |
|---|---|
| 1 | 1.1 |
| 2 | 2.5 |
| 3 | 8.43 |

| Тип материала | Процент брака |
|---|---|
| 1 | 0.3% |
| 2 | 0.12% |

## Запуск тестов

```bash
python -m pytest tests/ -v
```

## Автор
vadimkulishov — vadimkulishov05@gmail.com
