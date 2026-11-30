from sqlalchemy import Column, Float, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import relationship

from src.extensions import db
from src.models.invariante import Invariante
from src.models.simulacion_resultados import SimulacionResultados
from src.models.account_detail import AccountDetail
from src.models.collateral import Collateral

from flask import current_app

class SimulacionIsins(db.Model):
    __tablename__ = 'simulacion_isins'

    id_simulacion = Column(Integer,ForeignKey('simulacion_resultados.id'), primary_key= True)
    simulacion = relationship("SimulacionResultados")
    isin = Column(db.String, ForeignKey('yyyymmdd_universo_isin_enriquecido.isin'), primary_key= True)
    isin_fk =  relationship("Invariante")

    numero_titulos = Column(Float)
    titulos_pignorados = Column(Float)
 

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