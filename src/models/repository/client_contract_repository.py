from typing import Optional, List
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import text
from src.models.client_contract import ClientContract
from src.models.contract import Contract
from src.models.constants.intervention_type import InterventionType
from src.models.constants.guarantee_type import GuaranteeType
from src.models.constants.risky_product import RiskyProduct
from src.extensions import db
import pandas as pd
from flask import current_app

class ClientContractRepository:
    def __init__(self, session: Optional[Session] = None):
        self.session = session or db.session
        current_app.logger.info("ClientContractRepository inicializado con la sesión proporcionada.")

    def find_by_client_id(self, client_id: int) -> List[ClientContract]:
        try:
            current_app.logger.info("Buscando contratos para el cliente con ID: %d", client_id)
            contracts = self.session.query(ClientContract).filter(
            ClientContract.client_id == client_id
        ).all()
            current_app.logger.info("Se encontraron %d contratos para el cliente ID: %d", len(contracts), client_id)
            return contracts
        except Exception as e:
            current_app.logger.error("Error al buscar contratos por cliente ID: %d - %s", client_id, e)
            return []

    def find_by_contract_id(self, contract_id: int) -> List[ClientContract]:
        try:
            current_app.logger.info("Buscando contratos con ID: %d", contract_id)
            contracts = self.session.query(ClientContract).filter(
            ClientContract.contract_id == contract_id
            ).all()
            current_app.logger.info("Se encontraron %d contratos con ID: %d", len(contracts), contract_id)
            return contracts
        except Exception as e:
            current_app.logger.error("Error al buscar contratos por ID: %d - %s", contract_id, e)
            return []

    def find_by_client_code_and_contract_number(self, code: str, contract_number: str) -> Optional[ClientContract]:
        try:
            current_app.logger.info("Buscando colateral para el cliente con código: %s y número de contrato: %s", code, contract_number)
            colateral = self.session.query(ClientContract).filter(
            ClientContract.client.has(code=code),
            ClientContract.contract.has(contract_number=contract_number)
            ).first()
            return colateral
        except Exception as e:
            current_app.logger.error("Error al buscar colateral por códigos (cliente: %s, contrato: %s) - %s", code, contract_number, e)
            return None

    def find_by_client_id_and_contract_id(self, client_id: int, contract_id: int) -> Optional[ClientContract]:
        try:
            current_app.logger.info("Buscando contrato para el cliente ID: %d con contrato ID: %d", client_id, contract_id)
            contract = self.session.query(ClientContract).filter(
            ClientContract.client_id == client_id,
            ClientContract.contract_id == contract_id
            ).first()
            return contract
        except Exception as e:
            current_app.logger.error("Error al buscar contrato para cliente ID: %d y contrato ID: %d - %s", client_id, contract_id, e)
            return None

    def find_contracts_by_id_client(self, client_id: int) -> pd.DataFrame: 
        try:
            current_app.logger.info("Obteniendo contratos para el cliente con ID: %s", client_id)
            contracts = self.session.query(Contract, InterventionType, GuaranteeType, RiskyProduct).select_from(
                Contract
            ).join(
                ClientContract, Contract.id == ClientContract.contract_id
            ).join(
                InterventionType, ClientContract.intervention_type_id == InterventionType.id
            ).join(
                GuaranteeType, Contract.guarantee_type_id == GuaranteeType.id
            ).join(
                RiskyProduct, Contract.risky_product_id == RiskyProduct.id
            ).filter(
                ClientContract.client_id == client_id
            ).all()
    
            contracts_data = [{
                'contract_number': contract.contract_number,
                'intervention_type_name': intervention_type.name,
                'operation_currency':contract.operation_currency,
                'amount_granted_currency':contract.amount_granted_currency,
                'guarantee_type_name': guarantee_type.name,
                'product':risky_product.name,
                'id':contract.id 
            } for contract, intervention_type, guarantee_type, risky_product in contracts] 
            df = pd.DataFrame(contracts_data)
            current_app.logger.info("Se obtuvieron %d contratos para el cliente con ID: %s", len(contracts_data), client_id) 
            return df
        except Exception as e:
            current_app.logger.error("Error al obtener contratos para el cliente ID: %s - %s", client_id, e)
            return pd.DataFrame()

    def historify(self, hist_id: int) -> None:
        try:
            current_app.logger.info("Historificando contratos con ID histórico: %d", hist_id)
            sql = text("""
            INSERT INTO client_contract_his (
                client_id, contract_id, amount_guaranteed, created_date,
                end_date_of_the_intervention, modified_date, order_of_intervention,
                percentage_guaranteed, start_date_of_intervention, intervention_type_id,
                intervention_nature_id, historical_id
            )
            SELECT
                client_id, contract_id, amount_guaranteed, created_date,
                end_date_of_the_intervention, modified_date, order_of_intervention,
                percentage_guaranteed, start_date_of_intervention, intervention_type_id,
                intervention_nature_id, :histId
            FROM client_contract
            """)
            self.session.execute(sql, {"histId": hist_id})
            self.session.commit()
            current_app.logger.info("Historificación completada con éxito.")
        except Exception as e:
            current_app.logger.error("Error al historificar contratos: %s", e)
            self.session.rollback() 