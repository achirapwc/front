
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Optional
from src.models.constants.valuation_type import ValuationType
from src.extensions import db
from flask import current_app


class ValuationTypeRepository:
    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session
        current_app.logger.info("ValuationTypeRepository inicializado con la sesión proporcionada.")


    def find_all(self) -> List[ValuationType]:
        current_app.logger.info("Consultando todos los tipos de valoración.")
        try:
            valuation_types =  self.session.query(ValuationType).all()
            current_app.logger.info("Se encontraron %d tipos de valoración.", len(valuation_types))
            return valuation_types
        except Exception as e:
            current_app.logger.error("Error al obtener todos los tipos de valoración: %s", e)
            return []

    def find_by_id(self, id_: int) -> ValuationType:
        current_app.logger.info("Buscando tipo de valoración por ID: %d", id_)
        try:
            valuation_type = self.session.query(ValuationType).filter(ValuationType.id == id_).first()
            if valuation_type:
                current_app.logger.info("Tipo de valoración encontrado: %s", valuation_type)
            else:
                current_app.logger.warning("No se encontró tipo de valoración con ID: %d", id_)
            return valuation_type
        except Exception as e:
            current_app.logger.error("Error al buscar tipo de valoración por ID %d: %s", id_, e)
            return None

    def save(self, valuation_type: ValuationType) -> None:
        current_app.logger.info("Guardando tipo de valoración: %s", valuation_type)
        try:
            self.session.add(valuation_type)
            self.session.commit()
            current_app.logger.info("Tipo de valoración guardado exitosamente.")
        except Exception as e:
            current_app.logger.error("Error al guardar tipo de valoración: %s", e)
            self.session.rollback() 

    def historify(self, hist_id: int) -> None:
        try:
            sql = text("""
                INSERT INTO valuation_type_his (id, name, historical_id)
                SELECT id, name, :hist_id FROM valuation_type
            """)
            self.session.execute(sql, {"hist_id": hist_id})
            self.session.commit()
            current_app.logger.info("Historificación completada exitosamente para ID histórico: %d", hist_id)
        except Exception as e:
            current_app.logger.error("Error al historificar tipos de valoración: %s", e)
            self.session.rollback()