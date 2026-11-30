from sqlalchemy import ForeignKey, UniqueConstraint

from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.orm import Session

from sqlalchemy import UniqueConstraint, ForeignKey, func
from src.extensions import db
#from src.models.dto.collateral_dto import CollateralDto

from src.models.constants.collateral_type import CollateralType
from src.models.constants.asset_type import AssetType
from src.models.constants.collateral_guarantee_type import CollateralGuaranteeType
from src.models.constants.valuation_type import ValuationType

from flask import current_app

class Collateral(db.Model):
    __tablename__ = 'collateral'
    __table_args__ = (
        UniqueConstraint('code', name='COLLATERAL_CODE_UK'),
    )

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)

    client_collaterals = relationship("ClientCollateral", back_populates="collateral", cascade="all, delete-orphan")

    created_date = db.Column(db.DateTime, server_default=func.now(), nullable=False)
    modified_date = db.Column(db.DateTime, server_default=func.now(), onupdate=func.now())

    code = db.Column(db.String)

    type_id = db.Column(db.BigInteger, ForeignKey('collateral_type.id', name='COLLATERAL_TYPE_ID_FK'))
    type = relationship('CollateralType')

    asset_type_id = db.Column(db.BigInteger, ForeignKey('asset_type.id', name='ASSET_TYPE_ID_FK'))
    type_of_asset = relationship('AssetType')

    guarantee_type_id = db.Column(db.BigInteger, ForeignKey('collateral_guarantee_type.id', name='DOCUMENT_TYPE_ID_FK'))
    guarantee_type = relationship('CollateralGuaranteeType')

    cadastral_reference = db.Column(db.String)
    registration = db.Column(db.String)
    finca = db.Column(db.String)
    tome = db.Column(db.String)
    book = db.Column(db.String)
    foil = db.Column(db.String)
    idufir = db.Column(db.String)
    latitude = db.Column(db.String)
    length = db.Column(db.String)
    address = db.Column(db.String)
    number = db.Column(db.String)
    floor = db.Column(db.String)
    door = db.Column(db.String)
    postal_code = db.Column(db.String)
    locality = db.Column(db.String)
    province = db.Column(db.String)
    country = db.Column(db.String)

    current_account = db.Column(db.String)
    expiry_date_of_the_pledge = db.Column(db.Date)

    valuation_type_id = db.Column(db.BigInteger, ForeignKey('valuation_type.id', name='VALUATION_TYPE_ID_FK'))
    type_of_valuation = relationship('ValuationType')

    appraisal_value = db.Column(db.Float)
    appraisal_date = db.Column(db.Date)
    

    is_external = db.Column(db.Boolean, default=False)
    pledge_flag = db.Column(db.Boolean, default=False)

    comment = db.Column(db.String)
    haircut = db.Column(db.Float)

    @classmethod
    def from_dto(cls, dto,
                 collateral_type=None,
                 asset_type=None,
                 guarantee_type=None,
                 valuation_type=None):
        current_app.logger.info("Transformando DTO a objeto Collateral.")
        return cls(
            code=dto.code,
            type=collateral_type,
            type_of_asset=asset_type,
            guarantee_type=guarantee_type,
            cadastral_reference=dto.cadastral_reference,
            registration=dto.registration,
            finca=dto.finca,
            tome=dto.tome,
            book=dto.book,
            foil=dto.foil,
            idufir=dto.idufir,
            latitude=dto.latitude,
            length=dto.length,
            address=dto.address,
            number=dto.number,
            floor=dto.floor,
            door=dto.door,
            postal_code=dto.postal_code,
            locality=dto.locality,
            province=dto.province,
            country=dto.country,
            current_account=dto.current_account,
            expiry_date_of_the_pledge=dto.expiry_date_of_the_pledge,
            type_of_valuation=valuation_type,
            appraisal_value=dto.appraisal_value,
            appraisal_date=dto.appraisal_date,
            is_external=dto.is_external,
            pledge_flag=dto.pledge_flag,
            comment=dto.comment,
            haircut=dto.haircut
        )


def get_collateral_by_code(code: str):
    current_app.logger.info("Buscando colateral con código: %s", code)
    try:
        results = db.session.query(Collateral).filter(Collateral.code == code).all()
        if len(results) == 1:
            current_app.logger.info("Colateral encontrado con código: %s", code)
            return results[0]
        else:
            current_app.logger.warning("No se encontró colateral único para el código: %s", code)
            return None
    except Exception as e:
        current_app.logger.exception("Error al obtener colateral por código: %s", str(e))
        return None

@classmethod
def get_external_collaterals(session: Session):
    current_app.logger.info("Buscando colaterales externos.")
    try:
        external_collaterals = session.query(Collateral).filter(Collateral.is_external == True).all()
        current_app.logger.info("Colaterales externos encontrados: %d registros.", len(external_collaterals))
        return external_collaterals
    except Exception as e:
        current_app.logger.exception("Error al obtener colaterales externos: %s", str(e))
        return []


def create_collateral_from_dto(dto) -> Collateral:
    current_app.logger.info("Creando colateral desde DTO con código: %s", dto.code)
    try:
        collateral = Collateral()

        # Map scalar fields
        collateral.id = dto.id
        collateral.code = dto.code
        collateral.cadastral_reference = dto.cadastral_reference
        collateral.registration = dto.registration
        collateral.finca = dto.finca
        collateral.tome = dto.tome
        collateral.book = dto.book
        collateral.foil = dto.foil
        collateral.idufir = dto.idufir
        collateral.latitude = dto.latitude
        collateral.length = dto.length
        collateral.address = dto.address
        collateral.number = dto.number
        collateral.floor = dto.floor
        collateral.door = dto.door
        collateral.postal_code = dto.postal_code
        collateral.locality = dto.locality
        collateral.province = dto.province
        collateral.country = dto.country
        collateral.current_account = dto.current_account
        collateral.expiry_date_of_the_pledge = dto.expiry_date_of_the_pledge
        collateral.appraisal_value = dto.appraisal_value
        collateral.appraisal_date = dto.appraisal_date
        collateral.is_external = dto.is_external
        collateral.pledge_flag = dto.pledge_flag
        collateral.comment = dto.comment
        collateral.haircut = dto.haircut

        # Assign foreign key IDs
        collateral.type_id = dto.type_id
        collateral.asset_type_id = dto.type_of_asset_id
        collateral.guarantee_type_id = dto.type_of_guarantee_id
        collateral.valuation_type_id = dto.type_of_valuation_id

        current_app.logger.info("Colateral creado exitosamente desde DTO: %s", dto.code)
        return collateral
    
    except Exception as e:
        current_app.logger.exception("Error al crear colateral desde DTO: %s", str(e))
        return None

