
from dataclasses import dataclass
from typing import List

from src.models.attachment_info import AttachmentInfo

@dataclass
class AttachmentInfoDto:
    data: List[AttachmentInfo]
    item_name: str
    total_results: int