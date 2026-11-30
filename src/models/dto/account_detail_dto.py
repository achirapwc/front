from dataclasses import dataclass, field
from typing import List, Optional
from src.models.dto.securiry_price_dto import SecurityPriceDto
from src.models.account_detail import AccountDetail
from src.models.csv.TIT_csv import TITCsv


@dataclass
class AccountDetailDto:
    id: Optional[int] = None
    isin: Optional[str] = None  
    number_of_titles: Optional[float] = None
    number_of_available_titles: Optional[float] = None
    number_of_titles_pledged_in_other_guarantees: Optional[float] = None
    securityprices: Optional[List[SecurityPriceDto]] = field(default_factory=list)
    description: Optional[str] = None
    number_of_titles_pledged_in_this_guarantee: Optional[float] = None
    valuation_pledged_in_this_guarantee: Optional[float] = None

    @classmethod
    def from_account_detail(cls, account_detail:AccountDetail, number_of_titles_pledged_in_this_guarantee, valuation_pledged_in_this_guarantee):
        return cls(
            id=account_detail.id,
            isin=account_detail.isin,
            number_of_titles=account_detail.number_of_titles,
            description=account_detail.description,
            number_of_titles_pledged_in_this_guarantee=number_of_titles_pledged_in_this_guarantee,
            valuation_pledged_in_this_guarantee=valuation_pledged_in_this_guarantee
        )

    @classmethod
    def minimal(cls, isin, number_of_titles, description):
        return cls(
            isin=isin,
            number_of_titles=number_of_titles,
            description=description
        )
    

    @classmethod
    def from_tit_csv(cls, row:TITCsv, security_prices:List[SecurityPriceDto] ):

        dto = cls()
        dto.isin = row.isin
        dto.number_of_titles = row.number_titles
        dto.description = row.description
        dto.securityprices = security_prices

        return dto
