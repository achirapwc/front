from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional
from src.models.constants.rating import Rating
from src.extensions import db
from flask import current_app


class RatingRepository:
    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session
        current_app.logger.info("RatingRepository inicializado con la sesión proporcionada.")

    def find_by_name(self, name: str) -> Optional[Rating]:
        try:
            current_app.logger.info("Buscando retings por nombre: %d", name)
            ratings = (
                self.session.query(Rating)
                .filter(Rating.name == name)
                .one_or_none()
            )
            current_app.logger.info("Se encontraron %d ratings para el nombre: %d", len(ratings), name)
            return ratings
        except Exception as e:
            current_app.logger.error("Error al buscar ratings por nombre: %d - %s", name, e)
            return []


    def historify(self, hist_id: int) -> None:
        try:
            sql = text("""
                INSERT INTO rating_his (id, name, historical_id)
                SELECT id, name, :hist_id FROM rating
            """)
            self.session.execute(sql, {"hist_id": hist_id})
            self.session.commit()
        except Exception as e:
            current_app.logger.error("Error al historificar retings: %s", e)
            self.session.rollback() 