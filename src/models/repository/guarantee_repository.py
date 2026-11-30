from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text
from src.models.guarantee import Guarantee
from src.extensions import db
from flask import current_app

class GuaranteeRepository:

    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session
        current_app.logger.info("GuaranteeRepository inicializado con la sesión proporcionada.")

    def find_by_contract_id(self, contract_id: int) -> List[Guarantee]:
        try:
            current_app.logger.info("Buscando garantías por contrato ID: %d", contract_id)
            guarantees = self.session.query(Guarantee).filter(Guarantee.contract_id == contract_id).all()
            current_app.logger.info("Se encontraron %d garantías para el contrato ID: %d", len(guarantees), contract_id)
            return guarantees
        except Exception as e:
            current_app.logger.error("Error al buscar garantías por contrato ID: %d - %s", contract_id, e)
            return []
    
    def find_by_collateral_id(self, collateral_id: int) -> List[Guarantee]:
        try:
            current_app.logger.info("Buscando garantías por colateral ID: %d", collateral_id)
            guarantees = self.session.query(Guarantee).filter(Guarantee.collateral_id == collateral_id).all()
            current_app.logger.info("Se encontraron %d garantías para el colateral ID: %d", len(guarantees), collateral_id)
            return guarantees
        except Exception as e:
            current_app.logger.error("Error al buscar garantías por colateral ID: %d - %s", collateral_id, e)
            return []
    
    def find_by_collateral_id_and_contract_id(self, collateral_id: int, contract_id: int) -> Optional[Guarantee]:
        try:
            current_app.logger.info("Buscando garantía por colateral ID: %d y contrato ID: %d", collateral_id, contract_id)
            guarantee = (
                self.session.query(Guarantee)
                .filter(Guarantee.collateral_id == collateral_id, Guarantee.contract_id == contract_id)
                .first()
            )
            if guarantee:
                current_app.logger.info("Garantía encontrada: %s", guarantee)
            else:
                current_app.logger.warning("No se encontró garantía para colateral ID: %d y contrato ID: %d", collateral_id, contract_id)
            return guarantee
        except Exception as e:
            current_app.logger.error("Error al buscar garantías por colateral ID: %d y contrato ID: %d - %s", collateral_id, contract_id, e)
            return []

    def find_by_id_and_collateral_id(self, guarantee_id: int, collateral_id: int) -> Optional[Guarantee]:
        try:
            current_app.logger.info("Buscando garantía por ID: %d y colateral ID: %d", guarantee_id, collateral_id)
            guarantee =  (
                self.session.query(Guarantee)
                .filter(Guarantee.id == guarantee_id, Guarantee.collateral_id == collateral_id)
                .first()
            )
            if guarantee:
                current_app.logger.info("Garantía encontrada: %s", guarantee)
            else:
                current_app.logger.warning("No se encontró garantía para ID: %d y colateral ID: %d", guarantee_id, collateral_id)
            return guarantee
        except Exception as e:
            current_app.logger.error("Error al buscar garantías con intervención por colateral ID: %d - %s", collateral_id, e)
            return []

    def historify(self, hist_id: int) -> None:
        try:
            sql = text("""
                INSERT INTO guarantee_his (
                    id, amount_applied, created_date,
                    is_pledge_whole_account, modified_date,
                    percentage_applied, collateral_id, contract_id, historical_id
                )
                SELECT 
                    id, amount_applied, created_date,
                    is_pledge_whole_account, modified_date,
                    percentage_applied, collateral_id, contract_id, :hist_id AS historical_id
                FROM guarantee
            """)
            self.session.execute(sql, {"hist_id": hist_id})
            self.session.commit()
        except Exception as e:
            current_app.logger.error("Error al historificar garantías: %s", e)
            self.session.rollback() 