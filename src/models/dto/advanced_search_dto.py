from typing import List
from dataclasses import dataclass, field
from enum import Enum
from src.models.enums.order_type import OrderType

@dataclass
class AdvancedSearchDTO:
    order_by: str = field(default=None)
    order: OrderType = field(default=None)
    page: int = field(default=None)
    count: int = field(default=None)
    #filters: List[Filter] = field(default_factory=list)

    def __init__(self, order_by: str = None, order: OrderType = None, 
                 page: int = None, count: int = None,):# filters: List[Filter] = None):
        self.order_by = order_by
        self.order = order
        self.page = page
        self.count = count
        #self.filters = filters if filters is not None else []
