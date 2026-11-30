
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Optional
from src.models.constants.status import Status  
from src.extensions import db
from flask import current_app

class StatusRepository:
    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session
        current_app.logger.info("StatusRepository inicializado con la sesión proporcionada.")

    def find_all(self) -> List[Status]:
        current_app.logger.info("Consultando todos los estados.")
        try:
            all_status = self.session.query(Status).all()
            current_app.logger.info("Se encontraron %d estados.", len(all_status))
            return all_status
        except Exception as e:
            current_app.logger.error("Error al obtener todos los estados: %s", e)
            return []

    def find_by_id(self, status_id: int) -> Status:
        current_app.logger.info("Buscando estado por ID: %d", status_id)
        try:
            status = self.session.query(Status).filter(Status.id == status_id).first()
            if status:
                current_app.logger.info("Estado encontrado: %s", status)
            else:
                current_app.logger.warning("No se encontró estado con ID: %d", status_id)
            return status
        except Exception as e:
            current_app.logger.error("Error al buscar estado por ID %d: %s", status_id, e)
            return None

    def save(self, status: Status) -> None:
        current_app.logger.info("Guardando estado: %s", status)
        try:
            self.session.add(status)
            self.session.commit()
            current_app.logger.info("Estado guardado exitosamente.")
        except Exception as e:
            current_app.logger.error("Error al guardar estado: %s", e)
            self.session.rollback() 

    def historify(self, hist_id: int) -> None:
        try:
            sql = text("""
                INSERT INTO status_his (id, name, historical_id)
                SELECT id, name, :hist_id FROM status
            """)
            self.session.execute(sql, {"hist_id": hist_id})
            self.session.commit()
            current_app.logger.info("Historificación completada exitosamente para el ID histórico: %d", hist_id)
        except Exception as e:
            current_app.logger.error("Error al historificar estados: %s", e)
            self.session.rollback()