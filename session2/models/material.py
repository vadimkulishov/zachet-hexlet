
from dataclasses import dataclass, field
from typing import Optional

@dataclass
class Material:

    id: int
    title: str
    material_type_id: int
    material_type_name: str
    image: Optional[str]
    price: float
    quantity: int
    min_quantity: int
    package_quantity: int
    unit: str
    description: Optional[str]

    @property
    def needs_restock(self) -> bool:
        return self.quantity < self.min_quantity

    @property
    def is_overstocked(self) -> bool:
        if self.min_quantity <= 0:
            return True
        return self.quantity >= self.min_quantity * 3

    @property
    def purchase_needed(self) -> int:
        return max(0, self.min_quantity - self.quantity)

    def purchase_packages(self) -> int:
        needed = self.purchase_needed
        if needed == 0 or self.package_quantity <= 0:
            return 0
        import math
        return math.ceil(needed / self.package_quantity)

    def purchase_amount(self) -> float:
        packages = self.purchase_packages()
        return packages * self.package_quantity * self.price
