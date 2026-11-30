
from src.extensions import db
from sqlalchemy import Column, ForeignKey, Float, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from typing import Optional

from src.models.guarantee import Guarantee
from src.models.account_detail import AccountDetail
from src.models.dto.account_detail_dto import AccountDetailDto
from flask import current_app


class PledgedAssets(db.Model):
    __tablename__ = 'pledged_assets'

    id = Column(db.Integer, primary_key=True, autoincrement=True)

    guarantee_id = Column(db.BigInteger, ForeignKey('guarantee.id', name='GUARANTEE_ID_FK'))
    guarantee = relationship("Guarantee", backref="pledged_assets")

    account_detail_id = Column(db.BigInteger, ForeignKey('account_detail.id', name='ACCOUNT_DETAIL_ID_FK'))
    account_detail = relationship("AccountDetail", backref="pledged_assets")

    quantity = Column(Float)

    created_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    modified_date = Column(DateTime(timezone=True), server_default = func.now(), onupdate=func.now())

    def __init__(self, **kwargs):
        try:
            current_app.logger.info("Creando nuevo pledgedAssets con los siguientes datos: %s", kwargs)
            for key, value in kwargs.items():
                value = None if value == '' else value
                if hasattr(self, key):
                    setattr(self, key, value)
                else:
                    current_app.logger.warning("El pledgedAssets no tiene el atributo '%s'", key)
        except Exception as e:
            current_app.logger.error("Error al crear pledgedAssets: %s", e)

    def __repr__(self):
        return f"<PledgedAssets id={self.id}, quantity={self.quantity}>, guarantee_id={self.guarantee_id}>, account_detail_id={self.account_detail_id}>"