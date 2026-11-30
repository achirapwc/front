from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from src.extensions import db

from flask import current_app


class CollateralValuationRepository:

    def __init__(self, session: Optional[Session] = None):
        self.session = session or db.session
        current_app.logger.info("Inicializado CollateralValuationRepository con sesión: %s", self.session)


    def historify(self, hist_id: int) -> None:
        current_app.logger.info("Iniciando historificación de valuaciones de colaterales con histórico ID: %d", hist_id)
        sql = text("""
            INSERT INTO collateral_valuation_his (
                id, appraisal_date, appraised_value, collateral_identifier,
                created_date, modified_date, valuation_type, collateral_id, historical_id
            )
            SELECT
                id, appraisal_date, appraised_value, collateral_identifier,
                created_date, modified_date, valuation_type, collateral_id, :histId
            FROM collateral_valuation
        """)
        self.session.execute(sql, {"histId": hist_id})
        self.session.commit()
        current_app.logger.info("Valuaciones de colaterales historificadas correctamente, historial ID: %d", hist_id)

