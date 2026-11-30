
from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum

from src.models.enums.warning_level import WarningLevel

@dataclass
class FileGroupDto:
    name: Optional[str] = None
    files: List[str] = field(default_factory=list)
    warning_level: Optional[WarningLevel] = None
    msg: Optional[str] = None

    def __init__(
        self,
        files: Optional[List[str]] = None,
        name: Optional[str] = None,
        warning_level: Optional[WarningLevel] = None,
        msg: Optional[str] = None,
    ):
        self.files = files if files is not None else []
        self.name = name
        self.warning_level = warning_level
        self.msg = msg