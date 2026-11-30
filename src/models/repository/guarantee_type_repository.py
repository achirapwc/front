from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import text
from src.models.constants.guarantee_type import GuaranteeType
from src.extensions import db
from typing import List
from flask import current_app

class GuaranteeTypeRepository:

    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session
        current_app.logger.info("GuaranteeTypeRepository inicializado con la sesión proporcionada.")


    def historify(self, hist_id: int) -> None:
        try:
            sql = text("""
                INSERT INTO guarantee_type_his (id, name, historical_id)
                SELECT id, name, :hist_id AS historical_id FROM guarantee_type
            """)
            self.session.execute(sql, {"hist_id": hist_id})
            self.session.commit()
        except Exception as e:
            current_app.logger.error("Error al historificar tipos de garantía con historial ID %d: %s", hist_id, e)
            self.session.rollback()

    @staticmethod
    def find_all(session: Optional[Session] = None)-> List[GuaranteeType]:
        session = session or db.session
        current_app.logger.info("Consultando todos los tipos de garantía.")
        try:
            guarantee_types = session.query(GuaranteeType).all()
            current_app.logger.info("Se encontraron %d tipos de garantía.", len(guarantee_types))
            return guarantee_types
        except Exception as e:
            current_app.logger.error("Error al obtener todos los tipos de garantía: %s", e)
            return [] 