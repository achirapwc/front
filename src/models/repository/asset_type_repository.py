from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import text
from src.models.constants.asset_type import AssetType
from src.extensions import db
from typing import List, Optional
from flask import current_app


class AssetTypeRepository:

    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session

    @staticmethod
    def historify(hist_id: int, session: Optional[Session] = None) -> None:
        session = session or db.session
        sql = text("""
            INSERT INTO asset_type_his (id, name, historical_id)
            SELECT id, name, :histId
            FROM asset_type
        """)
        session.execute(sql, {"histId": hist_id})
        session.commit()

    @staticmethod
    def find_all(session: Optional[Session] = None)-> List[AssetType]:
        session = session or db.session
        current_app.logger.info("Consultando todos los AssetType.")
        try:
            asset_types = session.query(AssetType).all()
            current_app.logger.info("Se encontraron %d tipos de activos.", len(asset_types))
            return asset_types

        except Exception as e:
            current_app.logger.error("Error al obtener todos los tipos de activos: %s", e)
            return [] 