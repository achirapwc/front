
from datetime import datetime, date
from sqlalchemy import Column, Integer, Float, ForeignKey, DateTime, Date, UniqueConstraint, String, Boolean, func
from sqlalchemy.orm import relationship

from src.extensions import db

from src.models.constants.document_type import DocumentType
from src.models.constants.currency import Currency
from src.models.constants.company_type import Company

from src.models.economic_group import EconomicGroup

from flask import current_app


class Client(db.Model):
    __tablename__ = 'client'
    __table_args__ = (
        UniqueConstraint('code', name='CLIENT_CODE_UK'),
        {'extend_existing': True}
    )

    id = Column(Integer, primary_key=True, autoincrement=True)

    client_collaterals = relationship("ClientCollateral", back_populates="client", cascade='all, delete-orphan')


    created_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    modified_date = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    code = Column(String)
    source_system = Column(String)

    document_type_id = Column(Integer, ForeignKey('document_type.id'))
    document_type = relationship('DocumentType')

    document_number = Column(String)
    client_name = Column(String)
    first_surname = Column(String)
    second_surname = Column(String)
    accounting_sector = Column(String)
    activity_sector = Column(String)
    country_of_residence = Column(String)
    turnover_in_euros = Column(Float)
    assets_in_euro = Column(Float)
    annualfteeemployment = Column(Float)
    date_of_annual_accounts = Column(Date)
    num_empleados = Column(Integer)
    employees_band = Column(String)

    currency_id = Column(Integer, ForeignKey('currency.id'))
    currency = relationship('Currency')

    company_type_id = Column(Integer, ForeignKey('company.id'))
    company_type = relationship('Company')

    economic_group_id = Column(Integer, ForeignKey('economic_group.id'))
    economic_group = relationship('EconomicGroup')

    long_term_rating = Column(String)
    long_term_rating_agency = Column(String)
    date_of_the_long_term_rating = Column(Date)
    short_term_rating = Column(String)
    short_term_rating_agency = Column(String)
    date_of_the_short_term_rating = Column(Date)
    life_insurance_premium_amount = Column(Float)
    pension_funds = Column(Float)
    income_amount = Column(Float)
    is_active = Column(Boolean, default=False)
    start_date = Column(Date)
    end_date = Column(Date)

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