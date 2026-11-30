
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Optional
from src.models.constants.risky_product import RiskyProduct  
from src.extensions import db
from flask import current_app
import pandas as pd

class RiskyProductRepository:
    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session
        current_app.logger.info("RiskyProductRepository inicializado con la sesión proporcionada.")

    def find_all(self) -> List[RiskyProduct]:
        try:
            current_app.logger.info("Obteniendo todos los productos de riesgo")
            risky_product = self.session.query(RiskyProduct).all()
            current_app.logger.info("Se obtuvieron %d productos en riesgo", len(risky_product))
            return risky_product
        except Exception as e:
            current_app.logger.error("Error al obtener los productos en riesgo: %s", e)
            return pd.DataFrame()

    def historify(self, hist_id: int) -> None:
        try:
            sql = text("""
                INSERT INTO risky_product_his (id, name, historical_id)
                SELECT id, name, :hist_id FROM risky_product
            """)
            self.session.execute(sql, {"hist_id": hist_id})
            self.session.commit()
            current_app.logger.info("Historificación completada con éxito.")
        except Exception as e:
            current_app.logger.error("Error al historificar productos de riesgo: %s", e)
            self.session.rollback() 