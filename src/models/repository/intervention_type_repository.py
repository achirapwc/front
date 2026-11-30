from sqlalchemy.orm import Session
from src.extensions import db
from typing import List, Optional
from flask import current_app

class InterventionTypeRepository:
    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session
        current_app.logger.info("InterventionTypeRepository inicializado con la sesión proporcionada.")

    def historify(self, hist_id: int) -> None:
        try:
            sql = """
                INSERT INTO intervention_type_his (id, name, historical_id)
                SELECT id, name, :hist_id AS historical_id FROM intervention_type
            """
            self.session.execute(sql, {'hist_id': hist_id})
            self.session.commit()
        except Exception as e:
            current_app.logger.error("Error al historificar los tipos de intervención: %s", e)
            self.session.rollback()
