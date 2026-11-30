from datetime import datetime, date
from sqlalchemy import UniqueConstraint, ForeignKey, func
from sqlalchemy.orm import relationship
from src.extensions import db
 
from src.models.constants.risky_product import RiskyProduct
from src.models.constants.guarantee_type import GuaranteeType
from src.models.constants.deadline_unit import DeadlineUnit
from src.models.constants.periodicity import Periodicity
from src.models.constants.interest_rate_model import InterestRateMode
from src.models.constants.deprecation_rate import DepreciationRate
from src.models.constants.status import Status

class Invariante(db.Model):
    __tablename__ = 'yyyymmdd_universo_isin_enriquecido'
    __table_args__ = (
        UniqueConstraint('isin', name='ISIN'),
    )

    isin = db.Column(db.String, primary_key=True)
    nombre_activo = db.Column(db.String)
    desc_tipo_instrumento = db.Column(db.String)
    desc_pais = db.Column(db.String)
    precio = db.Column(db.Float)
    volatilidad = db.Column(db.Float)
    desc_moneda  = db.Column(db.String)
    desc_clase_activo = db.Column(db.String)
    segmento = db.Column(db.String)
    desc_mercado = db.Column(db.String)
    mic_mercado = db.Column(db.String)
    indice_principal = db.Column(db.String)
    ric_indice_princ = db.Column(db.String)
    elegible_por = db.Column(db.String)
    desc_bono = db.Column(db.String)
    sp_rating = db.Column(db.String)
    sp_rating_cp = db.Column(db.String)
    moodys_rating = db.Column(db.String)
    fitchs_rating = db.Column(db.String)
    issuer_rating = db.Column(db.String)
    prioridad_pagos = db.Column(db.String)
    vencimiento = db.Column(db.Date, nullable=True)
    rating = db.Column(db.String)
    nivel = db.Column(db.String)
    ecai = db.Column(db.String)
    fecha_posicion_fondo = db.Column(db.Date, nullable=True)
    lookthrough = db.Column(db.String)
    elegibilidad = db.Column(db.Float)
    haircut_vol = db.Column(db.Float)
    haircut_div = db.Column(db.Float)
    elegibilidad_hc  = db.Column(db.Float)


