from sqlalchemy.orm import Session
from src.extensions import db
from typing import Optional
from flask import current_app

class InterestRateModeRepository:
    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session
        current_app.logger.info("InterestRateModeRepository inicializado con la sesión proporcionada.")

    def historify(self, hist_id: int) -> None:
        try:
            sql = """
                INSERT INTO interest_rate_mode_his (id, name, historical_id)
                SELECT id, name, :hist_id AS historical_id FROM interest_rate_mode
            """
            self.session.execute(sql, {'hist_id': hist_id})
            self.session.commit()
        except Exception as e:
            current_app.logger.error("Error al historificar los modos de tasa de interés: %s", e)
            self.session.rollback()