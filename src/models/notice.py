from datetime import datetime, date
from sqlalchemy import UniqueConstraint, ForeignKey, func
from sqlalchemy.orm import relationship
from src.extensions import db

from src.models.contract import Contract
from flask import current_app

class Notice(db.Model):
    __tablename__ = 'notice'
    __table_args__ = (
        UniqueConstraint('id', name='CONTRACT_NUMBER_UK'),
    )

 
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
 
    created_date = db.Column('created_date', db.DateTime, server_default=func.now(), nullable=False)
    modified_date = db.Column('modified_date', db.DateTime, server_default=func.now(), onupdate=func.now())


    name = db.Column(db.String)
    description = db.Column(db.String)

    date = db.Column(db.Date)


    contract_id = db.Column(db.BigInteger, ForeignKey('contract.id', name='CONTRACT_ID_FK'))
    contract = relationship('Contract')


    def __init__(self, **kwargs):
        try:
            current_app.logger.info("Creando nueva instancia de Notice con datos: %s", kwargs)
            for key, value in kwargs.items():
                value = None if value == '' else value
                if hasattr(self, key):
                    setattr(self, key, value)
                else:
                    current_app.logger.warning("El atributo '%s' no está definido en Notice.", key)
        except Exception as e:
            current_app.logger.error("Error al inicializar Notice: %s", e)