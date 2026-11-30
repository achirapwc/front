from sqlalchemy import UniqueConstraint, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from src.extensions import db
from src.models.dto.securiry_price_dto import SecurityPriceDto
from src.models.account_detail import AccountDetail
from flask import current_app

class SecurityPrice(db.Model):
    __tablename__ = 'security_price'
    __table_args__ = (
        UniqueConstraint('account_detail_id', 'date', name='ACCOUNT_DETAIL_AND_DATE_UK'),
    )

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)

    created_date = db.Column('created_date', db.DateTime(timezone=True), server_default=func.now(), nullable=False)
    modified_date = db.Column('modified_date', db.DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    account_detail_id = db.Column(db.BigInteger, ForeignKey('account_detail.id', name='ACCOUNT_DETAIL_ID_FK'))
    account_detail = relationship('AccountDetail')

    price = db.Column(db.Float, nullable=True)
    valuation = db.Column(db.Float, nullable=True)
    date = db.Column(db.Date, nullable=True)

    def __init__(self, date=None, valuation=None, account_detail=None):
        try:
            current_app.logger.info("Creando nueva instancia de SecurityPrice con fecha de valoración: %s", date)
            self.date = date
            self.valuation = valuation
            self.account_detail = account_detail
        except Exception as e:
            current_app.logger.error("Error al inicializar SecurityPrice: %s", e)

    @classmethod
    def from_dto(cls, dto: 'SecurityPriceDto', account_detail: 'AccountDetail'):
        try:
            current_app.logger.info("Creando SecurityPrice a partir del DTO: %s", dto)
            return cls(
                date=dto.date_security_price,
                valuation=dto.valuation,
                account_detail=account_detail
            )
        except Exception as e:
            current_app.logger.error("Error al crear SecurityPrice desde DTO: %s", e)
            return None

    @staticmethod
    def get_security_prices_by_date_and_account(session, target_date, account_detail_id):
        try:
            current_app.logger.info("Obteniendo precios de seguridad para la fecha: %s y ID de detalle de cuenta: %d", target_date, account_detail_id)
            return session.query(SecurityPrice).filter(
                SecurityPrice.date == target_date,
                SecurityPrice.account_detail_id == account_detail_id
            ).all()
        except Exception as e:
            current_app.logger.error("Error al obtener precios de seguridad: %s", e)
            return []
