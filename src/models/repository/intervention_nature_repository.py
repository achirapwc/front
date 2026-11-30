from sqlalchemy.orm import Session
from src.extensions import db
from typing import Optional
from flask import current_app

class InterventionNatureRepository:
    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session
        current_app.logger.info("InterventionNatureRepository inicializado con la sesión proporcionada.")


    def historify(self, hist_id: int) -> None:
        try:
            sql = """
                INSERT INTO intervention_nature_his (id, name, historical_id)
                SELECT id, name, :hist_id AS historical_id FROM intervention_nature
            """
            self.session.execute(sql, {'hist_id': hist_id})
            self.session.commit()
        except Exception as e:
            current_app.logger.error("Error al historificar las naturalezas de tipo de intervención: %s", e)
            self.session.rollback()