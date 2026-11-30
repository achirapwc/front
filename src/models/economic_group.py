from src.extensions import db
from flask import current_app


class EconomicGroup(db.Model):
    __tablename__ = 'economic_group'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    description = db.Column(db.String, nullable=True)

    def __init__(self, **kwargs):
        try:
            current_app.logger.info("Creando nuevo contrato con los siguientes datos: %s", kwargs)
            for key, value in kwargs.items():
                value = None if value == '' else value
                if hasattr(self, key):
                    setattr(self, key, value)
                else:
                    current_app.logger.warning("El contrato no tiene el atributo '%s'", key)
        except Exception as e:
            current_app.logger.error("Error al crear contrato: %s", e)


