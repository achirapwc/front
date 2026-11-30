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
from flask import current_app
 
class Contract(db.Model):
    __tablename__ = 'contract'
    __table_args__ = (
        UniqueConstraint('contract_number', name='CONTRACT_NUMBER_UK'),
    )
 
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
 
    created_date = db.Column('created_date', db.DateTime, server_default=func.now(), nullable=False)
    modified_date = db.Column('modified_date', db.DateTime, server_default=func.now(), onupdate=func.now())
 
    contract_number = db.Column(db.String)
 
    sequence = db.Column(db.Integer)
 
    source_system = db.Column(db.String)
 
    risky_product_id = db.Column(db.BigInteger, ForeignKey('risky_product.id', name='RISKY_PRODUCT_ID_FK'))
    risky_product = relationship('RiskyProduct')
 
    risky_sub_product = db.Column(db.String)
 
    guarantee_type_id = db.Column(db.BigInteger, ForeignKey('guarantee_type.id', name='GUARANTEE_TYPE_ID_FK'))
    guarantee_type = relationship('GuaranteeType')
 
    operation_destination = db.Column(db.String)
 
    operation_currency = db.Column(db.String)
 
    amount_granted_currency = db.Column(db.Float)
    amount_granted_euros = db.Column(db.Float)
 
    deadline = db.Column(db.Integer)
 
    deadline_unit_id = db.Column(db.BigInteger, ForeignKey('deadline_unit.id', name='DEADLINE_UNIT_ID_FK'))
    deadline_unit = relationship('DeadlineUnit')
 
    banker = db.Column(db.String)
 
    office = db.Column(db.String)
 
    request_date = db.Column(db.Date)
    approval_date = db.Column(db.Date)
    notary_sign_date = db.Column(db.Date)
    formalization_date = db.Column(db.Date)
 
    operation_without_maturity = db.Column(db.Boolean)
 
    expiry_date = db.Column(db.Date)
    next_tacit_renewal_date = db.Column(db.Date)
 
    tactical_renewal_periodicity_id = db.Column(db.BigInteger, ForeignKey('periodicity.id', name='TACTICAL_RENEWAL_PERIODICITY_ID_FK'))
    tactical_renewal_periodicity = relationship('Periodicity', foreign_keys=[tactical_renewal_periodicity_id])
 
    interest_rate_mode_id = db.Column(db.BigInteger, ForeignKey('interest_rate_mode.id', name='INTEREST_RATE_MODE_ID_FK'))
    interest_rate_mode = relationship('InterestRateMode')

    periodicity_id = db.Column(db.BigInteger, ForeignKey('periodicity.id', name='PERIODICITY_ID_FK'))
    periodicity = relationship('Periodicity', foreign_keys=[periodicity_id])
 
    formalization_user = db.Column(db.String)
    approval_user = db.Column(db.String)
 
    initial_annual_interest_rate = db.Column(db.Float)
    end_date_of_the_initial_interest_rate = db.Column(db.Date)
 
    reference_index = db.Column(db.String)
    value_of_annual_interest_rate = db.Column(db.Float)
 
    next_repricing_date = db.Column(db.Date)
 
    bonuses_life_insurance = db.Column(db.Float)
    bonuses_investment_product_pension_fund = db.Column(db.Float)
    bonuses_payroll_recurring_income = db.Column(db.Float)
    bonuses_step_up_clause = db.Column(db.Float)
 
    portfolio_amount_under_step_up = db.Column(db.Float)
 
    maximum_allowable_drop = db.Column(db.Float)
 
    bonuses_other = db.Column(db.Float)
 
    interest_rate_floor = db.Column(db.Float)
    interest_rate_cap = db.Column(db.Float)
 
    depreciation_rate_id = db.Column(db.BigInteger, ForeignKey('depreciation_rate.id', name='DEPRECIATION_RATE_ID_FK'))
    depreciation_rate = relationship('DepreciationRate')
 
    principal_balloon = db.Column(db.Float)
 
    interest_instalments_periodicity_id = db.Column(db.BigInteger, ForeignKey('periodicity.id', name='INTEREST_INSTALMENTS_PERIODICITY_ID_FK'))
    interest_instalments_periodicity = relationship('Periodicity', foreign_keys=[interest_instalments_periodicity_id])
 
    principal_repayments_periodicity_id = db.Column(db.BigInteger, ForeignKey('periodicity.id', name='PRINCIPAL_PREPAYPERIODICITY_ID_FK'))
    principal_repayments_periodicity = relationship('Periodicity', foreign_keys=[principal_repayments_periodicity_id])
 
    date_of_the_next_instalment_of_principal = db.Column(db.Date)
    date_of_the_next_interest_payment = db.Column(db.Date)
 
    opening_commission = db.Column(db.Float)
    study_commission = db.Column(db.Float)
    maintenance_commission = db.Column(db.Float)
 
    maintenance_fee_periodicity_id = db.Column(db.BigInteger, ForeignKey('periodicity.id', name='MAINTENANCE_FEE_PERIODICITY_ID_FK'))
    maintenance_fee_periodicity = relationship('Periodicity', foreign_keys=[maintenance_fee_periodicity_id])
 
    date_of_the_next_maintenance_commission = db.Column(db.Date)
 
    non_availability_fee = db.Column(db.Float)
 
    availability_commission_periodicity_id = db.Column(db.BigInteger, ForeignKey('periodicity.id', name='AVAILABILITY_COMMISSION_PERIODICITY_ID_FK'))
    availability_commission_periodicity = relationship('Periodicity', foreign_keys=[availability_commission_periodicity_id])
 
    date_of_the_next_non_disposition_commission = db.Column(db.Date)
 
    change_of_conditions_fee = db.Column(db.Float)
    partial_cancellation_fee = db.Column(db.Float)
    total_cancellation_fee = db.Column(db.Float)
    commission = db.Column(db.Float)
 
    periodicity_of_the_guarantee_commission_id = db.Column(db.BigInteger, ForeignKey('periodicity.id', name='GUARANTEE_COMMISSION_PERIODICITY_ID_FK'))
    periodicity_of_the_guarantee_commission = relationship('Periodicity', foreign_keys=[periodicity_of_the_guarantee_commission_id])
 
    date_of_the_next_commission = db.Column(db.Date)
 
    rating_frequency_id = db.Column(db.BigInteger, ForeignKey('periodicity.id', name='RATING_FREQUENCY_ID_FK'))
    rating_frequency = relationship('Periodicity', foreign_keys=[rating_frequency_id])
 
    margin_call = db.Column(db.Float)
    stop_out = db.Column(db.Float)
    valuation_limit_in_euro = db.Column(db.Float)
    spread = db.Column(db.Float)
 
    credit_proposal = db.Column(db.String)
    pdf_contract = db.Column(db.String)
 
    status_id = db.Column(db.BigInteger, ForeignKey('status.id', name='STATUS_ID_FK'))
    status = relationship('Status')
 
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