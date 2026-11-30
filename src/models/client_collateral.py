from sqlalchemy import ForeignKey, ForeignKeyConstraint, Integer, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from src.extensions import db 

from src.models.collateral import Collateral
from src.models.client import Client
from flask import current_app


class ClientCollateral(db.Model):
    __tablename__ = 'client_collateral'

    collateral_id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(['collateral_id'], ['collateral.id'], name='fk_client_collateral_collateral'),
        ForeignKeyConstraint(['client_id'], ['client.id'], name='fk_client_collateral_client'),
    )

    collateral = relationship("Collateral", back_populates="client_collaterals")
    client = relationship("Client", back_populates="client_collaterals")

    intervention_type_id = db.Column(db.Integer, ForeignKey('intervention_type.id', name='INTERVENTION_TYPE_ID_FK'))
    intervention_type = relationship("InterventionType")

    created_date = db.Column(DateTime, default=func.now(), nullable=False)
    modified_date = db.Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)

    def __init__(self, **kwargs):
        try:
            current_app.logger.info("Creando nueva instancia de ClientCollateral con datos: %s", kwargs)
            for key, value in kwargs.items():
                value = None if value == '' else value
                if hasattr(self, key):
                    setattr(self, key, value)
                else:
                    current_app.logger.warning("El atributo '%s' no está definido en ClientCollateral.", key)
        except Exception as e:
            current_app.logger.error("Error al inicializar ClientCollateral: %s", e)