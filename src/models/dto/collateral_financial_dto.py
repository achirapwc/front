from dataclasses import dataclass
from typing import Optional
from src.models.account_detail import AccountDetail  

@dataclass
class CollateralFinancialDto:
    id: Optional[int] = None
    isin: Optional[str] = None
    number_of_titles: Optional[float] = None
    valuation: Optional[float] = None
    number_of_titles_pledged: Optional[float] = None
    number_of_titles_available: Optional[float] = None
    description: Optional[str] = None

    @classmethod
    def from_account_detail(
        cls,
        account_detail: AccountDetail,
        valuation: Optional[float],
        number_of_titles_pledged: Optional[float],
        number_of_titles_available: Optional[float]
    ) -> 'CollateralFinancialDto':
        return cls(
            id=account_detail.id,
            isin=account_detail.isin,
            number_of_titles=account_detail.number_of_titles,
            valuation=valuation,
            number_of_titles_pledged=number_of_titles_pledged,
            number_of_titles_available=number_of_titles_available,
            description=account_detail.description
        )
