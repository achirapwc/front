from sqlalchemy import UniqueConstraint, ForeignKey
from src.extensions import db
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func 
from src.models.collateral import Collateral 
from src.extensions import db
from flask import current_app

class AccountDetail(db.Model):
    __tablename__ = 'account_detail'
    __table_args__ = (
        UniqueConstraint('collateral_id', 'isin', name='COLLATERAL_AND_ISIN_UK'),
    )

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)

    created_date = db.Column(db.DateTime(timezone=True), server_default=func.now(), nullable=False)
    modified_date = db.Column(db.DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    collateral_id = db.Column(db.BigInteger, ForeignKey('collateral.id', name='COLLATERAL_ID_FK'), nullable=True)
    collateral = relationship('Collateral') 

    isin = db.Column(db.String, nullable=True)
    number_of_titles = db.Column(db.Float, nullable=True)
    description = db.Column(db.String, nullable=True)

    def __init__(self, **kwargs):
        try:
            current_app.logger.info("Creando nueva instancia de AccountDetail con datos: %s", kwargs)
            for key, value in kwargs.items():
                value = None if value == '' else value
                if hasattr(self, key):
                    setattr(self, key, value)
                else:
                    current_app.logger.warning("El atributo '%s' no está definido en AccountDetail.", key)
        except Exception as e:
            current_app.logger.error("Error al inicializar AccountDetail: %s", e)