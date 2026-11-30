from dataclasses import dataclass
from typing import Optional
from datetime import date
from src.models.client import Client
from src.models.contract import Contract

from src.models.client_contract import ClientContract
from src.models.constants.risky_product import RiskyProduct
from src.models.constants.guarantee_type import GuaranteeType


@dataclass
class ClientContractDto:
    # POST fields
    client_id: Optional[int] = None
    contract_id: Optional[int] = None
    intervention_type_id: Optional[int] = None
    nature_of_intervention_id: Optional[int] = None

    # GET fields
    client_name: Optional[str] = None
    first_surname: Optional[str] = None
    second_surname: Optional[str] = None
    intervention_type: Optional[str] = None
    number: Optional[str] = None
    sequence: Optional[int] = None
    client_code: Optional[str] = None
    nature_of_intervention: Optional[str] = None

    # COMMON fields
    order_of_intervention: Optional[int] = None
    percentage_guaranteed: Optional[float] = None
    amount_guaranteed: Optional[float] = None
    operation_currency: Optional[str] = None
    risky_product: Optional[str] = None
    guarantee_type: Optional[str] = None
    amount_granted_currency: Optional[float] = None
    start_date_of_intervention: Optional[date] = None
    end_date_of_the_intervention: Optional[date] = None

    @classmethod
    def from_client_contract(cls, client_contract: ClientContract):
        client: Client = client_contract.client
        contract: Contract = client_contract.contract
        intervention_type = client_contract.intervention_type
        nature = client_contract.nature_of_intervention
        risky_product:RiskyProduct = contract.risky_product if contract else None
        guarantee_type: GuaranteeType = contract.guarantee_type if contract else None

        return cls(
            client_id=client.id if client else None,
            contract_id=contract.id if contract else None,
            intervention_type_id=intervention_type.id if intervention_type else None,
            intervention_type=intervention_type.name if intervention_type else None,
            nature_of_intervention_id=nature.id if nature else None,
            nature_of_intervention=nature.name if nature else None,
            client_name=client.client_name if client else None,
            first_surname=client.first_surname if client else None,
            second_surname=client.second_surname if client else None,
            client_code=client.code if client else None,
            number=contract.contract_number if contract else None,
            sequence=contract.sequence if contract else None,
            order_of_intervention=client_contract.order_of_intervention,
            percentage_guaranteed=client_contract.percentage_guaranteed,
            amount_guaranteed=client_contract.amount_guaranteed,
            start_date_of_intervention=client_contract.start_date_of_intervention,
            end_date_of_the_intervention=client_contract.end_date_of_the_intervention,
            operation_currency=contract.operation_currency if contract else None,
            amount_granted_currency=contract.amount_granted_currency if contract else None,
            risky_product=risky_product.name if risky_product else None,
            guarantee_type=guarantee_type.name if guarantee_type else None
        )
