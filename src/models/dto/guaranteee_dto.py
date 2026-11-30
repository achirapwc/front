from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional
from src.models.dto.account_detail_dto import AccountDetailDto
from src.models.dto.collateral_info_dto import CollateralInfoDto
from src.models.dto.collateral_financial_dto import CollateralFinancialDto

from src.models.collateral import Collateral
from src.models.guarantee import Guarantee

@dataclass
class GuaranteeDto:
    id: Optional[int] = None
    contract_id: Optional[int] = None
    collateral_id: Optional[int] = None

    contract_number: Optional[str] = None
    contract_sequence: Optional[int] = None
    collateral_code: Optional[str] = None

    percentage_applied: Optional[float] = None
    amount_applied: Optional[float] = None
    is_pledge_whole_account: bool = False

    accounts_detail: List['AccountDetailDto'] = field(default_factory=list)

    # Collateral fields
    collateral_type: Optional[str] = None
    current_account: Optional[str] = None
    appraisal_value: Optional[float] = None

    # Date field - assumes ISO format strings or date objects
    date_guarantee: Optional[date] = None

    # Portfolio table
    financial: List['CollateralFinancialDto'] = field(default_factory=list)

    # Guarantee menu info
    collaterals_info: List['CollateralInfoDto'] = field(default_factory=list)

    total_valuation: Optional[float] = None

    # Constructor replacements (classmethods) for convenience
    @classmethod
    def from_guarantee_and_collateral(cls, guarantee: Guarantee, collateral: Collateral):
        # guarantee and collateral are assumed to be objects with similar attributes to the Java model
        return cls(
            id=guarantee.id,
            contract_id=guarantee.contract.id if guarantee.contract else None,
            collateral_id=guarantee.collateral.id if guarantee.collateral else None,
            contract_number=guarantee.contract.contract_number if guarantee.contract else None,
            contract_sequence=guarantee.contract.sequence if guarantee.contract else None,
            collateral_code=guarantee.collateral.code if guarantee.collateral else None,
            percentage_applied=guarantee.percentage_applied,
            amount_applied=guarantee.amount_applied,
            collateral_type=collateral.type.name if collateral.type else None,
            appraisal_value=collateral.appraisal_value,
            current_account=collateral.current_account,
            is_pledge_whole_account=guarantee.is_pledge_whole_account,
        )

    @classmethod
    def from_basic(cls, contract_number: str, collateral_code: str, percentage_applied: float, is_pledge_whole_account: bool):
        return cls(
            contract_number=contract_number,
            collateral_code=collateral_code,
            percentage_applied=percentage_applied,
            is_pledge_whole_account=is_pledge_whole_account,
        )
