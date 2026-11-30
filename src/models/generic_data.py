
from abc import ABC, abstractmethod
from typing import Any

class GenericData(ABC):
    @abstractmethod
    def get_id(self) -> int:
        pass

    @abstractmethod
    def get_data(self) -> Any:
        pass