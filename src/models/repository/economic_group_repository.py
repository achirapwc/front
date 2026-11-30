from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import text
from src.models.economic_group import EconomicGroup
from src.extensions import db
from flask import current_app

class EconomicGroupRepository:

    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session

    def find_by_description(self, description: str) -> Optional[EconomicGroup]:
        try:
            current_app.logger.info("Buscando grupo económico por descripción: %s", description)
            group = self.session.query(EconomicGroup).filter(EconomicGroup.description == description).first()
            return group
        except Exception as e:
            current_app.logger.error("Error al buscar grupo económico por descripción '%s': %s", description, e)
            return None
        
    def find_by_id(self, id: str) -> Optional[EconomicGroup]:
        try:
            current_app.logger.info("Buscando grupo economico por ID: %s", id)
            group = self.session.query(EconomicGroup).filter(EconomicGroup.id == id).first()
            return group 
        except Exception as e:
            current_app.logger.error("Error al buscar grupo economico por ID '%s': %s", id, e)
            return None
          
    def historify(self, hist_id: int) -> None:
        try:
            current_app.logger.info("Historificando grupos economicos con históricos ID: %d", hist_id)
            sql = text("""
                INSERT INTO economic_group_hist (id, description, historical_id)
                SELECT id, description, :hist_id AS historical_id FROM economic_group
            """)
            self.session.execute(sql, {"hist_id": hist_id})
            self.session.commit()
            current_app.logger.info("Historificación de grupos económicos completada con éxito.")
        except Exception as e:
            current_app.logger.error("Error al historificar grupos económicos: %s", e)
            self.session.rollback()

    def find_all(self) -> List[EconomicGroup]:
        try:
            current_app.logger.info("Consultando todos los grupos economicos.")
            groups = self.session.query(EconomicGroup).all()
            return groups
        except Exception as e:
            current_app.logger.error("Error al consultar todos los grupos economicos: %s", e)
            return []