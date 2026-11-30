from sqlalchemy import UniqueConstraint
from src.extensions import db
from sqlalchemy import Column, String, DateTime, func
from flask import current_app



class FeatureFlag(db.Model):

    __tablename__ = 'feature_flags'
    __table_args__ = (
    UniqueConstraint('name', name='name'),
    )

    name = Column(String(64), primary_key=True)
    value = Column(String(32), nullable=False)
    modified_date = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())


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