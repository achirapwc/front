from src.extensions import db
from flask import current_app


class RepricingPrmtr(db.Model):
    __tablename__ = 'repricing_prmtr' 

    reference_date = db.Column(db.Date, primary_key=True)
    reference_index = db.Column(db.String, primary_key=True)
    value_of_interest_rate = db.Column(db.Float, nullable=True)
    timestamp = db.Column(db.TIMESTAMP, nullable=True)

    def __init__(self, **kwargs):
        try:
            current_app.logger.info("Creando nuevo registro de RepricingPrmtr con dato: %s", kwargs)
            for key, value in kwargs.items():
                value = None if value == '' else value
                if hasattr(self, key):
                    setattr(self, key, value)
                else:
                    current_app.logger.warning("El registro no tiene el atributo '%s'", key)
        except Exception as e:
            current_app.logger.error("Error al crear contrato: %s", e)


