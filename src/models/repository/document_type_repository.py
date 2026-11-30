from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import text
from src.models.constants.document_type import DocumentType
from src.extensions import db
from flask import current_app

class DocumentTypeRepository:

    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session

    def find_by_name(self, name: str) -> Optional[DocumentType]:
        try:
            current_app.logger.info("Buscando tipo de documento por nombre: %s", name)
            document_type = self.session.query(DocumentType).filter(DocumentType.name == name).first()
            return document_type
        except Exception as e:
            current_app.logger.error("Error al buscar tipo de documento por nombre '%s': %s", name, e)
            return None
        
    def find_by_id(self, id: str) -> Optional[DocumentType]:
        try:
            current_app.logger.info("Buscando tipo de documento por ID: %s", id)
            document_type = self.session.query(DocumentType).filter(DocumentType.id == id).first()
            return document_type 
        except Exception as e:
            current_app.logger.error("Error al buscar tipo de documento por ID '%s': %s", id, e)
            return None
          
    def historify(self, hist_id: int) -> None:
        try:
            current_app.logger.info("Historificando tipos de documentos con históricos ID: %d", hist_id)
            sql = text("""
                INSERT INTO document_type_his (id, name, historical_id)
                SELECT id, name, :hist_id AS historical_id FROM document_type
            """)
            self.session.execute(sql, {"hist_id": hist_id})
            self.session.commit()
            current_app.logger.info("Historificación de tipos de documentos completada con éxito.")
        except Exception as e:
            current_app.logger.error("Error al historificar tipos de documentos: %s", e)
            self.session.rollback()

    def find_all(self) -> List[DocumentType]:
        try:
            current_app.logger.info("Consultando todos los tipos de documentos.")
            document_types = self.session.query(DocumentType).all()
            return document_types
        except Exception as e:
            current_app.logger.error("Error al consultar todos los tipos de documentos: %s", e)
            return []