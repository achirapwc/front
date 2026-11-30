from dataclasses import dataclass, field
from typing import Optional, List, Set
from datetime import date

from src.models.dto.collateral_info_dto import CollateralInfoDto
from src.models.dto.collateral_financial_dto import CollateralFinancialDto
from src.models.dto.account_detail_dto import AccountDetailDto
from src.models.csv.TIT_csv import TITCsv
from src.models.client_collateral import ClientCollateral
from src.models.collateral import Collateral

@dataclass
class CollateralDto:
    id: Optional[int] = None
    client_id: Optional[int] = None
    client_code: Optional[str] = None
    code: Optional[str] = None
    type: Optional[str] = None
    type_id: Optional[int] = None
    type_of_asset: Optional[str] = None
    type_of_asset_id: Optional[int] = None
    type_of_guarantee: Optional[str] = None
    type_of_guarantee_id: Optional[int] = None
    cadastral_reference: Optional[str] = None
    registration: Optional[str] = None
    finca: Optional[str] = None
    tome: Optional[str] = None
    book: Optional[str] = None
    foil: Optional[str] = None
    idufir: Optional[str] = None
    latitude: Optional[str] = None
    length: Optional[str] = None
    address: Optional[str] = None
    number: Optional[str] = None
    floor: Optional[str] = None
    door: Optional[str] = None
    postal_code: Optional[str] = None
    locality: Optional[str] = None
    province: Optional[str] = None
    country: Optional[str] = None
    is_external: bool = False
    current_account: Optional[str] = None
    expiry_date_of_the_pledge: Optional[date] = None
    pledge_flag: bool = False
    type_of_valuation: Optional[str] = None
    type_of_valuation_id: Optional[int] = None
    appraisal_value: Optional[float] = None
    appraisal_date: Optional[date] = None
    percentage_applied: Optional[float] = None
    amount_applied: Optional[float] = None
    pledge_whole_account: bool = False

    # Additional fields for GET/POST usage
    financial: Optional[List['CollateralFinancialDto']] = field(default_factory=list)
    account_details: Optional[List['AccountDetailDto']] = field(default_factory=list)
    collaterals_info: Optional[Set['CollateralInfoDto']] = field(default_factory=set)

    intervention_type: Optional[str] = None
    intervention_type_id: Optional[int] = None
    total_collateral_valuation: Optional[float] = None
    comment: Optional[str] = None
    haircut: Optional[float] = None

    
    @classmethod
    def from_tit_csv(cls, row:TITCsv):

        dto = cls()
        dto.code = row.code
        dto.current_account = row.code
        dto.id = 2
        dto.type_of_guarantee_id = 2


        return dto



    @classmethod
    def from_client_collateral(cls, client_collateral:ClientCollateral):
        c:Collateral = client_collateral.collateral
        dto = cls()

        if c:
            dto.id = c.id
            dto.code = c.code
            dto.cadastral_reference = c.cadastral_reference
            dto.registration = c.registration
            dto.finca = c.finca
            dto.tome = c.tome
            dto.book = c.book
            dto.foil = c.foil
            dto.idufir = c.idufir
            dto.latitude = c.latitude
            dto.length = c.length
            dto.address = c.address
            dto.number = c.number
            dto.floor = c.floor
            dto.door = c.door
            dto.postal_code = c.postal_code
            dto.locality = c.locality
            dto.province = c.province
            dto.country = c.country
            dto.current_account = c.current_account
            dto.is_external = c.is_external
            dto.expiry_date_of_the_pledge = c.expiry_date_of_the_pledge
            dto.appraisal_value = c.appraisal_value
            dto.appraisal_date = c.appraisal_date
            dto.pledge_flag = c.pledge_flag
            dto.haircut = c.haircut

            if c.type:
                dto.type = c.type.name
                dto.type_id = c.type.id

            if c.type_of_asset:
                dto.type_of_asset = c.type_of_asset.name
                dto.type_of_asset_id = c.type_of_asset.id

            if c.guarantee_type:
                dto.type_of_guarantee = c.guarantee_type.name
                dto.type_of_guarantee_id = c.guarantee_type.id

            if c.type_of_valuation:
                dto.type_of_valuation = c.type_of_valuation.name
                dto.type_of_valuation_id = c.type_of_valuation.id

        client = client_collateral.client
        if client:
            dto.client_id = client.id
            dto.client_code = client.code

        intervention = client_collateral.intervention_type
        if intervention:
            dto.intervention_type = intervention.name
            dto.intervention_type_id = intervention.id

        return dto

    @classmethod
    def from_collateral_details(cls, collateral_details: Set['CollateralInfoDto']):
        return cls(collaterals_info=collateral_details)

    @classmethod
    def from_collateral(cls, collateral:Collateral):
        dto = cls()

        dto.id = collateral.id
        dto.code = collateral.code
        dto.cadastral_reference = collateral.cadastral_reference
        dto.registration = collateral.registration
        dto.finca = collateral.finca
        dto.tome = collateral.tome
        dto.book = collateral.book
        dto.foil = collateral.foil
        dto.idufir = collateral.idufir
        dto.latitude = collateral.latitude
        dto.length = collateral.length
        dto.address = collateral.address
        dto.number = collateral.number
        dto.floor = collateral.floor
        dto.door = collateral.door
        dto.postal_code = collateral.postal_code
        dto.locality = collateral.locality
        dto.province = collateral.province
        dto.country = collateral.country
        dto.current_account = collateral.current_account
        dto.is_external = collateral.is_external
        dto.expiry_date_of_the_pledge = collateral.expiry_date_of_the_pledge
        dto.appraisal_value = collateral.appraisal_value
        dto.appraisal_date = collateral.appraisal_date
        dto.pledge_flag = collateral.pledge_flag
        dto.haircut = collateral.haircut

        if collateral.type:
            dto.type = collateral.type.name
            dto.type_id = collateral.type.id
            if dto.type_id in (6, 7):
                dto.comment = collateral.comment

        if collateral.type_of_asset:
            dto.type_of_asset = collateral.type_of_asset.name
            dto.type_of_asset_id = collateral.type_of_asset.id

        if collateral.guarantee_type:
            dto.type_of_guarantee = collateral.guarantee_type.name
            dto.type_of_guarantee_id = collateral.guarantee_type.id

        if collateral.type_of_valuation:
            dto.type_of_valuation = collateral.type_of_valuation.name
            dto.type_of_valuation_id = collateral.type_of_valuation.id

        return dto
