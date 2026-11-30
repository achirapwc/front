
from dataclasses import dataclass
from datetime import date
from typing import Optional 

@dataclass
class ClientDto:
    id: Optional[int] = None
    code: Optional[str] = None
    source_system: Optional[str] = None
    document_type: Optional[str] = None
    document_type_id: Optional[int] = None
    document_number: Optional[str] = None
    name: Optional[str] = None
    first_surname: Optional[str] = None
    second_surname: Optional[str] = None
    accounting_sector: Optional[str] = None
    activity_sector: Optional[str] = None
    country_of_residence: Optional[str] = None
    turnover_in_euros: Optional[float] = None
    assets_in_euro: Optional[float] = None
    annualfteeemployment: Optional[float] = None
    date_of_annual_accounts: Optional[date] = None
    long_term_rating: Optional[str] = None
    long_term_rating_agency: Optional[str] = None
    date_of_the_long_term_rating: Optional[date] = None
    short_term_rating: Optional[str] = None
    short_term_rating_agency: Optional[str] = None
    date_of_the_short_term_rating: Optional[date] = None
    life_insurance_premium_amount: Optional[float] = None
    pension_funds: Optional[float] = None
    income_amount: Optional[float] = None
    is_active: bool = False
    start_date: Optional[date] = None
    end_date: Optional[date] = None

    @classmethod
    def from_client(cls, client):
        from src.models.client import Client
        client = Client
        dto = cls(
            id=client.id,
            code=client.code,
            source_system=client.source_system,
            document_number=client.document_number,
            name=client.client_name,
            first_surname=client.first_surname,
            second_surname=client.second_surname,
            accounting_sector=client.accounting_sector,
            country_of_residence=client.country_of_residence,
            turnover_in_euros=client.turnover_in_euros,
            assets_in_euro=client.assets_in_euro,
            annualfteeemployment=client.annualfteeemployment,
            date_of_annual_accounts=client.date_of_annual_accounts,
            long_term_rating_agency=client.long_term_rating_agency,
            long_term_rating=client.long_term_rating,
            date_of_the_long_term_rating=client.date_of_the_long_term_rating,
            short_term_rating_agency=client.short_term_rating_agency,
            short_term_rating=client.short_term_rating,
            date_of_the_short_term_rating=client.date_of_the_short_term_rating,
            life_insurance_premium_amount=client.life_insurance_premium_amount,
            pension_funds=client.pension_funds,
            income_amount=client.income_amount,
            activity_sector=client.activity_sector,
            is_active=client.is_active,
            start_date=client.start_date,
            end_date=client.end_date
        )

        if client.document_type:
            dto.document_type = client.document_type.name
            dto.document_type_id = client.document_type.id

        return dto