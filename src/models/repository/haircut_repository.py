
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text 
from src.models.prmt_haircut import PrmtHaircut
from src.models.generic_data import GenericData  
from src.extensions import db
from flask import current_app

class HaircutRepository:

    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session
        current_app.logger.info("HaircutRepository inicializado con la sesión proporcionada.")

    def save_all_stateless(self, haircut_data: List[PrmtHaircut], batch_size: int) -> None:
        try:
            for i in range(0, len(haircut_data), batch_size):
                batch = haircut_data[i:i+batch_size]
                self.session.bulk_save_objects(batch)
                self.session.flush()
            self.session.commit()
            current_app.logger.info("Se guardaron exitosamente los haircuts.")
        except Exception as e:
            current_app.logger.error("Error al guardar haircuts: %s", e)
            self.session.rollback()

    def delete_all_stateless(self, haircut_data: List[GenericData], batch_size: int) -> None:
        try:
            # Assuming GenericData has id attribute
            ids = [item.id for item in haircut_data]
            for i in range(0, len(ids), batch_size):
                batch_ids = ids[i:i+batch_size]
                self.session.query(PrmtHaircut).filter(PrmtHaircut.id.in_(batch_ids)).delete(synchronize_session=False)
                self.session.flush()
            self.session.commit()
            current_app.logger.info("Se eliminaron exitosamente los haircuts.")
        except Exception as e:
            current_app.logger.error("Error al eliminar haircuts: %s", e)
            self.session.rollback()

    def update_all_stateless(self, haircut_data: List[PrmtHaircut], batch_size: int) -> None:
        try:
            # SQLAlchemy does not have a direct bulk update, you need to merge or do raw queries
            for i in range(0, len(haircut_data), batch_size):
                batch = haircut_data[i:i+batch_size]
                for item in batch:
                    self.session.merge(item)
                self.session.flush()
            self.session.commit()
            current_app.logger.info("Se actualizaron exitosamente los haircuts.")
        except Exception as e:
            current_app.logger.error("Error al actualizar haircuts: %s", e)
            self.session.rollback()

    def find_all_generic_data(self) -> List[GenericData]:
        try:
            current_app.logger.info("Consultando todos los PrmtHaircut.")
            # Assuming GenericData can be constructed with id and data (isin)
            result = self.session.query(PrmtHaircut.id.label("id"), PrmtHaircut.isin.label("data")).all()
            current_app.logger.info("Se encontraron %d haircuts.", len(result))
            return [GenericData(id=row.id, data=row.data) for row in result]
        except Exception as e:
            current_app.logger.error("Error al obtener todos los datos genéricos: %s", e)
            return []

    def find_by_isin(self, isin: str) -> Optional[PrmtHaircut]:
        try:
            current_app.logger.info("Buscando haircut por ISIN: %s", isin)
            haircut = self.session.query(PrmtHaircut).filter(PrmtHaircut.isin == isin).first()
            current_app.logger.info("Resultado de búsqueda por ISIN: %s", haircut)
            return haircut
        except Exception as e:
            current_app.logger.error("Error al buscar haircut por ISIN %s: %s", isin, e)
            return None

    def find_all_paginated(self, page: int, page_size: int):
        try:
            current_app.logger.info("Consultando haircuts paginados: página %d, tamaño %d", page, page_size)
            query = self.session.query(PrmtHaircut)
            # Simple pagination:
            paginated_result = query.offset(page * page_size).limit(page_size).all()
            current_app.logger.info("Se encontraron %d haircuts en la página %d.", len(paginated_result), page)
            return paginated_result
        except Exception as e:
            current_app.logger.error("Error al obtener haircuts paginados: %s", e)
            return []


    def historify(self, hist_id: int) -> None:
        try:
            sql = text("""
                INSERT INTO prmt_haircut_his
                (id, created_date, modified_date, isin, haircut5, haircut10, haircut20, observations, comment, historical_id)
                SELECT
                id, created_date, modified_date, isin, haircut5, haircut10, haircut20, observations, comment, :hist_id
                FROM prmt_haircut
            """)
            self.session.execute(sql, {"hist_id": hist_id})
            self.session.commit()
            current_app.logger.info("Historificación completada exitosamente para el ID histórico: %d", hist_id)
        except Exception as e:
            current_app.logger.error("Error al historificar haircuts: %s", e)
            self.session.rollback() 