from dataclasses import dataclass
from typing import Optional
from src.models.client_collateral import ClientCollateral
from src.models.collateral import Collateral
from src.models.client import Client
from src.models.constants.intervention_type import InterventionType

@dataclass
class ClientCollateralDto:
    id: Optional[int] = None  # clientId
    collateral_code: Optional[str] = None
    client_code: Optional[str] = None
    document_type: Optional[str] = None
    document_type_id: Optional[int] = None
    document_number: Optional[str] = None
    country_of_residence: Optional[str] = None
    accounting_sector: Optional[str] = None
    activity_sector: Optional[str] = None
    intervention_type: Optional[str] = None
    intervention_type_id: Optional[int] = None
    name: Optional[str] = None
    first_surname: Optional[str] = None
    second_surname: Optional[str] = None

    @classmethod
    def from_client_collateral(cls, client_collateral:ClientCollateral):
        client: Client = client_collateral.client
        collateral: Collateral = client_collateral.collateral
        doc_type = client.document_type
        intervention: InterventionType = client_collateral.intervention_type

        return cls(
            id=client.id,
            collateral_code=collateral.code,
            client_code=client.code,
            document_number=client.document_number,
            country_of_residence=client.country_of_residence,
            accounting_sector=client.accounting_sector,
            activity_sector=client.activity_sector,
            name=client.client_name,
            first_surname=client.first_surname,
            second_surname=client.second_surname,
            document_type=doc_type.name if doc_type else None,
            document_type_id=doc_type.id if doc_type else None,
            intervention_type=intervention.name if intervention else None,
            intervention_type_id=intervention.id if intervention else None
        )
