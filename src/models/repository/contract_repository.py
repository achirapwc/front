
from src.models.contract import Contract
from src.extensions import db
from typing import List, Set, Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.orm.query import Query
from src.models.contract import Contract
from src.models.constants.guarantee_type import GuaranteeType
from src.models.constants.risky_product import RiskyProduct
 
from src.extensions import db
from flask import current_app


class ContractRepository:

    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session
        current_app.logger.info("ContractRepository inicializado con la sesión proporcionada.")

    def find_all(pagination):
        try:
            current_app.logger.info("Consultando todos los contratos con paginación: página %d, tamaño %d", pagination.page, pagination.per_page)
            contracts = Contract.query.paginate(
                page=pagination.page,
                per_page=pagination.per_page,
                error_out=False
            )
            current_app.logger.info("Total contratos encontrados: %d", len(contracts.items))
            return contracts
        except Exception as e:
            current_app.logger.error("Error al obtener todos los contratos: %s", e)
            return None

    def find_contracts_by_advanced_search(self, advanced_search_dto, pagination):
        # Implement the advanced search logic here
        query = Contract.query
        # Apply filters based on advanced_search_dto
        return query.paginate(
            page=pagination.page,
            per_page=pagination.per_page,
            error_out=False
        )

    def find_all_contract_numbers(self):
        return self.session.query(Contract.contract_number).all()

    def find_all_generic_data(self):
        return self.session.query(
            Contract.id.label('id'),
            Contract.contract_number.label('data')
        ).all()

    def find_contract_by_type_risk_product(self,risk_product_ids: Set[int]):
        return self.session.query(
            Contract.id.label('id'),
            Contract.contract_number.label('data')
        ).filter(Contract.risky_product_id.in_(risk_product_ids)).all()
    

    def find_contract_by_contract_number(self,contract_number: str)-> Optional[Contract]:

        return self.session.query(Contract).filter(Contract.contract_number == contract_number).first()
    
    def find_contracts_by_ids(self, contract_ids: List[int]) -> List[Contract]:
        return self.session.query(Contract).filter(
            Contract.id.in_(contract_ids)
        ).all()
    def find_risk_guarantee_by_contract(self,contract_id):
        result = self.session.query(Contract,GuaranteeType, RiskyProduct
                                  ).join(
                                        GuaranteeType, Contract.guarantee_type_id == GuaranteeType.id
                                ).join(
                                        RiskyProduct, Contract.risky_product_id == RiskyProduct.id
                                ).filter(Contract.id==contract_id).first()
        if result:
            return result
        else:
            return None, None, None  
        
    def historify(self,hist_id: int) -> None:

        sql = text("""
            INSERT INTO contract_his (
                id, amount_granted_currency, amount_granted_euros, approval_date,
                approval_user, banker, bonuses_investment_product_pension_fund, bonuses_life_insurance,
                bonuses_other, bonuses_payroll_recurring_income, bonuses_step_up_clause, change_of_conditions_fee,
                commission, contract_number, created_date, credit_proposal, date_of_the_next_commission, date_of_the_next_instalment_of_principal,
                date_of_the_next_interest_payment, date_of_the_next_maintenance_commission, date_of_the_next_non_disposition_commission,
                deadline, end_date_of_the_initial_interest_rate, expiry_date, formalization_date, formalization_user,
                initial_annual_interest_rate, interest_rate_cap, interest_rate_floor, maintenance_commission,
                margin_call, maximum_allowable_drop, modified_date, next_repricing_date, next_tacit_renewal_date,
                non_availability_fee, notary_sign_date, office, opening_commission, operation_currency, operation_destination,
                operation_without_maturity, partial_cancellation_fee, pdf_contract, portfolio_amount_under_step_up,
                principal_balloon, reference_index, request_date, risky_sub_product, sequence, source_system,
                spread, stop_out, study_commission, total_cancellation_fee, valuation_limit_in_euro, value_of_annual_interest_rate,
                deadline_unit_id, depreciation_rate_id, guarantee_type_id, interest_rate_mode_id, interest_instalments_periodicity_id,
                principal_repayments_periodicity_id, periodicity_of_the_guarantee_commission_id, maintenance_fee_periodicity_id,
                availability_commission_periodicity_id, rating_frequency_id, periodicity_id, risky_product_id,
                status_id, tactical_renewal_periodicity_id, historical_id
            )
            SELECT
                id, amount_granted_currency, amount_granted_euros, approval_date,
                approval_user, banker, bonuses_investment_product_pension_fund, bonuses_life_insurance,
                bonuses_other, bonuses_payroll_recurring_income, bonuses_step_up_clause, change_of_conditions_fee,
                commission, contract_number, created_date, credit_proposal, date_of_the_next_commission, date_of_the_next_instalment_of_principal,
                date_of_the_next_interest_payment, date_of_the_next_maintenance_commission, date_of_the_next_non_disposition_commission,
                deadline, end_date_of_the_initial_interest_rate, expiry_date, formalization_date, formalization_user,
                initial_annual_interest_rate, interest_rate_cap, interest_rate_floor, maintenance_commission,
                margin_call, maximum_allowable_drop, modified_date, next_repricing_date, next_tacit_renewal_date,
                non_availability_fee, notary_sign_date, office, opening_commission, operation_currency, operation_destination,
                operation_without_maturity, partial_cancellation_fee, pdf_contract, portfolio_amount_under_step_up,
                principal_balloon, reference_index, request_date, risky_sub_product, sequence, source_system,
                spread, stop_out, study_commission, total_cancellation_fee, valuation_limit_in_euro, value_of_annual_interest_rate,
                deadline_unit_id, depreciation_rate_id, guarantee_type_id, interest_rate_mode_id, interest_instalments_periodicity_id,
                principal_repayments_periodicity_id, periodicity_of_the_guarantee_commission_id, maintenance_fee_periodicity_id,
                availability_commission_periodicity_id, rating_frequency_id, periodicity_id, risky_product_id,
                status_id, tactical_renewal_periodicity_id, :histId as historical_id
            FROM contract
        """)
        self.session.execute(sql, {"histId": hist_id})
        self.session.commit()

    # The following are example implementations of the distinct queries with case-insensitive LIKE filtering.
    def find_distinct_operation_destination_containing_like_ignore_case(self,pagination, text_search: str) -> List[str]:
        query = self.sessionquery(Contract.operation_destination.distinct())\
            .filter(Contract.operation_destination.ilike(f'%{text_search}%'))\
            .order_by(Contract.operation_destination)
        if pagination:
            query = query.offset(pagination.offset).limit(pagination.limit)
        return [r[0] for r in query.all()]

    def find_distinct_banker_containing_like_ignore_case(self,pagination, text_search: str) -> List[str]:
        query = self.session.query(Contract.banker.distinct())\
            .filter(Contract.banker.ilike(f'%{text_search}%'))\
            .order_by(Contract.banker)
        if pagination:
            query = query.offset(pagination.offset).limit(pagination.limit)
        return [r[0] for r in query.all()]

    def find_distinct_office_containing_like_ignore_case(self,pagination, text_search: str) -> List[str]:
        query = self.session.query(Contract.office.distinct())\
            .filter(Contract.office.ilike(f'%{text_search}%'))\
            .order_by(Contract.office)
        if pagination:
            query = query.offset(pagination.offset).limit(pagination.limit)
        return [r[0] for r in query.all()]

    def find_distinct_approval_user_containing_like_ignore_case(self,pagination, text_search: str) -> List[str]:
        query = self.session.query(Contract.approval_user.distinct())\
            .filter(Contract.approval_user.ilike(f'%{text_search}%'))\
            .order_by(Contract.approval_user)
        if pagination:
            query = query.offset(pagination.offset).limit(pagination.limit)
        return [r[0] for r in query.all()]

    def find_distinct_formalization_user_containing_like_ignore_case(self,pagination, text_search: str) -> List[str]:
        query = self.session.query(Contract.formalization_user.distinct())\
            .filter(Contract.formalization_user.ilike(f'%{text_search}%'))\
            .order_by(Contract.formalization_user)
        if pagination:
            query = query.offset(pagination.offset).limit(pagination.limit)
        return [r[0] for r in query.all()]

    def find_distinct_reference_index_containing_like_ignore_case(self,pagination, text_search: str) -> List[str]:
        query = self.session.query(Contract.reference_index.distinct())\
            .filter(Contract.reference_index.ilike(f'%{text_search}%'))\
            .order_by(Contract.reference_index)
        if pagination:
            query = query.offset(pagination.offset).limit(pagination.limit)
        return [r[0] for r in query.all()]


    def select_contracts_to_inactive(self,contracts_ids: List[int]) -> List[Contract]:
        return self.session.query(Contract).filter(Contract.id.in_(contracts_ids)).all()
    
    def delete(self, contract: Contract) -> None:
        try:
            current_app.logger.info("Eliminando contrato ID: %d", contract.id)
            self.session.delete(contract)
            self.session.commit()
            current_app.logger.info("Contrato ID %d eliminado exitosamente.", contract.id)
        except Exception as e:
            current_app.logger.error("Error al eliminar contrato ID %d: %s", contract.id, e)
            self.session.rollback()

    def find_contract_by_id(self, contract_id: int) -> Optional[Contract]:
        try:
            current_app.logger.info("Buscando contrato por ID: %s", contract_id)
            contract = self.session.get(Contract, contract_id)
            if contract:
                current_app.logger.info("Contrato encontrado: %s", contract)
            else:
                current_app.logger.warning("No se encontró contrato con ID: %d", contract_id)
            return contract
        except Exception as e:
            current_app.logger.error("Error al buscar contrato ID %d: %s", contract_id, e)
            return None
