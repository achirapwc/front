from sqlalchemy import Column, Integer, String, Float
from src.extensions import db
from flask import current_app

class SimulacionResultados(db.Model):
    __tablename__ = 'simulacion_resultados'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    simulation_name = Column(String(255))
    importe_credito = Column(Float) 
    valor_cartera = Column(Float)
    valor_fondos = Column(Float)
    valor_bonos = Column(Float)
    valor_acciones = Column(Float)
    valor_efectivo = Column(Float)
    valor_recortado_cartera = Column(Float)
    importe_maximo_prestable = Column(Float)
    ltv_cartera = Column(Float)
    cobertura_inicial = Column(Float)
    margin_call = Column(Float)
    stop_out = Column(Float)
    apr = Column(Float)
    consumo_k = Column(Float)
    tipo = Column(Float)
    intereses_anuales = Column(Float)
    densidad = Column(Float)
    roe = Column(String(25))
    tipo_cliente = Column(String(25))
    grupo_economico = Column(String(25))
    divisa_ingresos = Column(String(25))
    plazo_credito = Column(Integer)
    margen = Column(Float)
    modalidad_interes = Column(Integer)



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