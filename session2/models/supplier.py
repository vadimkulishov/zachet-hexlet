
from dataclasses import dataclass
from typing import Optional

@dataclass
class Supplier:

    id: int
    name: str
    supplier_type: Optional[str]
    inn: Optional[str]
    quality_rating: Optional[int]
    start_date: Optional[str]
