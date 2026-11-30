from datetime import datetime, date
from sqlalchemy import Column, Integer, Float, ForeignKey, DateTime, Date
from sqlalchemy.orm import relationship
from src.extensions import db
from src.models.client import Client
from src.models.contract import Contract
from src.models.constants.intervention_nature import InterventionNature
from src.models.constants.intervention_type import InterventionType
from flask import current_app


class ClientContract(db.Model):
    __tablename__ = 'client_contract'

    contract_id = db.Column(db.Integer, db.ForeignKey('contract.id'), primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('client.id'), primary_key=True)

    contract = relationship("Contract")
    client = relationship("Client")

    created_date = db.Column(DateTime, default=datetime.utcnow, nullable=False)
    modified_date = db.Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    intervention_type_id = db.Column(db.Integer, db.ForeignKey('intervention_type.id'))
    intervention_type = relationship("InterventionType")

    order_of_intervention = db.Column(db.Integer)

    intervention_nature_id = db.Column(db.Integer, db.ForeignKey('intervention_nature.id'))
    intervention_nature = relationship("InterventionNature")

    percentage_guaranteed = db.Column(db.Float)
    amount_guaranteed = db.Column(db.Float)
    start_date_of_intervention = db.Column(Date)
    end_date_of_the_intervention = db.Column(Date)

    def __init__(self, **kwargs):
        try:
            current_app.logger.info("Creando una nueva instancia de ClientContract con los siguientes parámetros: %s", kwargs)
            for key, value in kwargs.items():
                value = None if value == '' else value
                if hasattr(self, key):
                    setattr(self, key, value)
                else:
                    current_app.logger.warning("El atributo '%s' no está definido en ClientContract.", key)
        except Exception as e:
            current_app.logger.error("Error al inicializar ClientContract: %s", e)