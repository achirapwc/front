
from abc import ABC, abstractmethod
from typing import Any


class GenericRelationData(ABC):

    @abstractmethod
    def get_id_parent(self) -> int:
        pass

    @abstractmethod
    def get_id_child(self) -> int:
        pass

    @abstractmethod
    def get_data(self) -> Any:
        pass
