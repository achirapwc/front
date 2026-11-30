from sqlalchemy import UniqueConstraint, ForeignKey, func
from sqlalchemy.orm import relationship
from src.extensions import db
from src.models.contract import Contract
from src.models.collateral import Collateral
from flask import current_app

class Guarantee(db.Model):
    __tablename__ = 'guarantee'
    __table_args__ = (
        UniqueConstraint('contract_id', 'collateral_id', name='CONTRACT_AND_COLLATERAL_UK'),
    )

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)

    contract_id = db.Column(db.BigInteger, ForeignKey('contract.id', name='CONTRACT_ID_FK'))
    contract = relationship('Contract')

    collateral_id = db.Column(db.BigInteger, ForeignKey('collateral.id', name='COLLATERAL_ID_FK'))
    collateral = relationship('Collateral')

    created_date = db.Column(db.DateTime, default=func.now(), nullable=False)
    modified_date = db.Column(db.DateTime, default=func.now(), onupdate=func.now(), nullable=False)

    percentage_applied = db.Column(db.Float)
    amount_applied = db.Column(db.Float)

    is_pledge_whole_account = db.Column(db.Boolean, default=False, nullable=False)

    def __init__(self, **kwargs):
        try:
            current_app.logger.info("Creando nueva instancia de Guarantee con datos: %s", kwargs)
            for key, value in kwargs.items():
                value = None if value == '' else value
                if hasattr(self, key):
                    setattr(self, key, value)
                else:
                    current_app.logger.warning("El atributo '%s' no está definido en Guarantee.", key)
        except Exception as e:
            current_app.logger.error("Error al inicializar Guarantee: %s", e)

        
    def __repr__(self):
        return (
            f"<Guarantee(id={self.id},contract_id={self.contract_id}, collateral_id={self.collateral_id}, percentage_applied={self.percentage_applied}, amount_applied={self.amount_applied}, is_pledge_whole_account={self.is_pledge_whole_account})>"
        )