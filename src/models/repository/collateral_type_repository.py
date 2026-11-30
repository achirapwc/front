from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import text
from src.models.constants.collateral_type import CollateralType
from src.extensions import db

from flask import current_app


class CollateralTypeRepository:

    def __init__(self, session: Optional[Session] = None):
        self.session = session or db.session
        current_app.logger.info("Inicializado CollateralTypeRepository con sesión: %s", self.session)

    def find_all(self) -> List[CollateralType]:
        current_app.logger.info("Buscando todos los tipos de colaterales.")
        return self.session.query(CollateralType).all()

    def historify(self, hist_id: int) -> None:
        current_app.logger.info("Iniciando historificación de tipos de colaterales con histórico ID: %d", hist_id)
        sql = text("""
            INSERT INTO collateral_type_his (id, name, historical_id)
            SELECT id, name, :histId FROM collateral_type
        """)
        self.session.execute(sql, {"histId": hist_id})
        self.session.commit()
        current_app.logger.info("Tipos de colaterales historificados correctamente, historial ID: %d", hist_id)
