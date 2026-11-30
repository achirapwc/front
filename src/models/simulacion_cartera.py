from sqlalchemy import Column, Integer, ForeignKey
from src.extensions import db

from src.models.simulacion_resultados import SimulacionResultados
from src.models.client import Client
from src.models.collateral import Collateral
from sqlalchemy.orm import relationship
from flask import current_app


class SimulacionCartera(db.Model):
    __tablename__ = "simulacion_cartera"

    id_simulacion = Column(
        Integer,
        ForeignKey("simulacion_resultados.id"),
        primary_key=True
    )
    simulacion = relationship('SimulacionResultados')




    id_cliente = Column(
        Integer,
        ForeignKey("client.id"),
        nullable=False
    )
    cliente = relationship('Client')

    id_cartera = Column(
        Integer,
        ForeignKey("collateral.id"),
        primary_key=True
    )
    cartera = relationship('Collateral')



    def __init__(self, **kwargs):
        try:
            for key, value in kwargs.items():
                value = None if value == '' else value
                if hasattr(self, key):
                    setattr(self, key, value)
                else:
                    pass
        except Exception as e:
            current_app.logger.error(e)
