from pydantic import BaseModel, Field
from typing import Optional
from datetime import date
from src.models.contract import Contract

class ContractDto(BaseModel):
    id: Optional[int]
    number: Optional[str]
    sequence: Optional[int]
    source_system: Optional[str]
    risky_product: Optional[str]
    risky_product_id: Optional[int]
    risky_sub_product: Optional[str]
    guarantee_type: Optional[str]
    guarantee_type_id: Optional[int]
    operation_destination: Optional[str]
    operation_currency: Optional[str]
    amount_granted_currency: Optional[float]
    amount_granted_euros: Optional[float]
    deadline: Optional[int]
    deadline_unit: Optional[str]
    deadline_unit_id: Optional[int]
    banker: Optional[str]
    office: Optional[str]
    request_date: Optional[date]
    approval_date: Optional[date]
    notary_sign_date: Optional[date]
    formalization_date: Optional[date]
    operation_without_maturity: Optional[bool]
    expiry_date: Optional[date]
    next_tacit_renewal_date: Optional[date]
    tactical_renewal_periodicity: Optional[str]
    tactical_renewal_periodicity_id: Optional[int]
    interest_rate_mode: Optional[str]
    interest_rate_mode_id: Optional[int]
    formalization_user: Optional[str]
    approval_user: Optional[str]
    initial_annual_interest_rate: Optional[float]
    end_date_of_the_initial_interest_rate: Optional[date]
    reference_index: Optional[str]
    value_of_annual_interest_rate: Optional[float]
    repricing_periodicity: Optional[str]
    repricing_periodicity_id: Optional[int]
    next_repricing_date: Optional[date]
    bonuses_life_insurance: Optional[float]
    bonuses_investment_product_pension_fund: Optional[float]
    bonuses_payroll_recurring_income: Optional[float]
    bonuses_step_up_clause: Optional[float]
    portfolio_amount_under_step_up: Optional[float]
    maximum_allowable_drop: Optional[float]
    bonuses_other: Optional[float]
    interest_rate_floor: Optional[float]
    interest_rate_cap: Optional[float]
    depreciation_rate: Optional[str]
    depreciation_rate_id: Optional[int]
    principal_balloon: Optional[float]
    periodicity_of_interest_instalments: Optional[str]
    periodicity_of_interest_instalments_id: Optional[int]
    periodicity_of_principal_repayments: Optional[str]
    periodicity_of_principal_repayments_id: Optional[int]
    date_of_the_next_instalment_of_principal: Optional[date]
    date_of_the_next_interest_payment: Optional[date]
    opening_commission: Optional[float]
    study_commission: Optional[float]
    maintenance_commission: Optional[float]
    periodicity_of_the_maintenance_fee: Optional[str]
    periodicity_of_the_maintenance_fee_id: Optional[int]
    date_of_the_next_maintenance_commission: Optional[date]
    non_availability_fee: Optional[float]
    periodicity_of_the_non_availability_commission: Optional[str]
    periodicity_of_the_non_availability_commission_id: Optional[int]
    date_of_the_next_non_disposition_commission: Optional[date]
    change_of_conditions_fee: Optional[float]
    partial_cancellation_fee: Optional[float]
    total_cancellation_fee: Optional[float]
    commission: Optional[float]
    periodicity_of_the_guarantee_commission: Optional[str]
    periodicity_of_the_guarantee_commission_id: Optional[int]
    date_of_the_next_commission: Optional[date]
    rating_frequency: Optional[str]
    rating_frequency_id: Optional[int]
    margin_call: Optional[float]
    stop_out: Optional[float]
    valuation_limit_in_euro: Optional[float]
    spread: Optional[float]
    credit_proposal: Optional[str]
    pdf_contract: Optional[str]
    status_id: Optional[int]
    status_name: Optional[str]
    outstanding_balance: Optional[float]


    @classmethod
    def from_contract_and_balance(cls, contract: Contract, outstanding_balance: Optional[float] = None):
        return cls(
            id=contract.id,
            number=contract.contract_number,
            sequence=contract.sequence,
            source_system=contract.source_system,
            risky_sub_product=contract.risky_sub_product,
            operation_destination=contract.operation_destination,
            operation_currency=contract.operation_currency,
            amount_granted_currency=contract.amount_granted_currency,
            amount_granted_euros=contract.amount_granted_euros,
            deadline=contract.deadline,
            banker=contract.banker,
            office=contract.office,
            request_date=contract.request_date,
            approval_date=contract.approval_date,
            notary_sign_date=contract.notary_sign_date,
            formalization_date=contract.formalization_date,
            operation_without_maturity=contract.operation_without_maturity,
            expiry_date=contract.expiry_date,
            next_tacit_renewal_date=contract.next_tacit_renewal_date,
            formalization_user=contract.formalization_user,
            approval_user=contract.approval_user,
            valuation_limit_in_euro=contract.valuation_limit_in_euro,
            credit_proposal=contract.credit_proposal,
            pdf_contract=contract.pdf_contract,
            portfolio_amount_under_step_up=contract.portfolio_amount_under_step_up,
            end_date_of_the_initial_interest_rate=contract.end_date_of_the_initial_interest_rate,
            reference_index=contract.reference_index,
            next_repricing_date=contract.next_repricing_date,
            bonuses_payroll_recurring_income=contract.bonuses_payroll_recurring_income,
            date_of_the_next_instalment_of_principal=contract.date_of_the_next_instalment_of_principal,
            date_of_the_next_interest_payment=contract.date_of_the_next_interest_payment,
            date_of_the_next_maintenance_commission=contract.date_of_the_next_maintenance_commission,
            date_of_the_next_commission=contract.date_of_the_next_commission,
            outstanding_balance=outstanding_balance,
        )