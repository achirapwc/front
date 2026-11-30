from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import text
from src.models.constants.company_type import Company
from src.extensions import db
from flask import current_app

class CompanyTypeRepository:

    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session

    def find_by_description(self, description: str) -> Optional[Company]:
        try:
            current_app.logger.info("Buscando tipo de empresa por description: %s", description)
            company_type = self.session.query(Company).filter(Company.description == description).first()
            return company_type
        except Exception as e:
            current_app.logger.error("Error al buscar tipo de empresa por description '%s': %s", description, e)
            return None
        
    def find_by_id(self, id: str) -> Optional[Company]:
        try:
            current_app.logger.info("Buscando tipo de empresa por ID: %s", id)
            company_type = self.session.query(Company).filter(Company.id == id).first()
            return company_type 
        except Exception as e:
            current_app.logger.error("Error al buscar tipo de empresa por ID '%s': %s", id, e)
            return None
          
    def historify(self, hist_id: int) -> None:
        try:
            current_app.logger.info("Historificando tipos de empresas con históricos ID: %d", hist_id)
            sql = text("""
                INSERT INTO company_his (id, description, historical_id)
                SELECT id, description, :hist_id AS historical_id FROM company
            """)
            self.session.execute(sql, {"hist_id": hist_id})
            self.session.commit()
            current_app.logger.info("Historificación de tipos de empresas completada con éxito.")
        except Exception as e:
            current_app.logger.error("Error al historificar tipos de empresas: %s", e)
            self.session.rollback()

    def find_all(self) -> List[Company]:
        try:
            current_app.logger.info("Consultando todos los tipos de documentos.")
            company_types = self.session.query(Company).all()
            return company_types
        except Exception as e:
            current_app.logger.error("Error al consultar todos los tipos de documentos: %s", e)
            return []