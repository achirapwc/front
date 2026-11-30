
from dataclasses import dataclass, field
from typing import List
from src.models.dto.file_group_dto import FileGroupDto  


@dataclass
class FileGroupData:
    file_name_list: List[FileGroupDto] = field(default_factory=list)
    multi_selection: bool = False
    child_multi_selection: bool = True
