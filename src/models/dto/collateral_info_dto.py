from dataclasses import dataclass, field
from typing import List, Optional
from src.models.collateral import Collateral
from account_detail_dto import AccountDetailDto  

@dataclass
class CollateralInfoDto:
    id: Optional[int] = None
    name: Optional[str] = None
    collateral_type: Optional[str] = None
    collateral_type_id: Optional[int] = None
    account_details: List[AccountDetailDto] = field(default_factory=list)
    total_percentage_available: Optional[float] = None
    total_amount_available: Optional[float] = None
    guarantee_pledge_plus_available_percentage: Optional[float] = None
    guarantee_pledge_plus_available_amount: Optional[float] = None

    @classmethod
    def from_collateral(cls, collateral: Collateral, 
                        total_percentage_available: Optional[float], 
                        total_amount_available: Optional[float]) -> 'CollateralInfoDto':
        dto = cls(
            id=collateral.id,
            name=collateral.code,
            total_percentage_available=total_percentage_available,
            total_amount_available=total_amount_available
        )

        if collateral.type is not None:
            dto.collateral_type = collateral.type.name
            dto.collateral_type_id = collateral.type.id

        return dto
