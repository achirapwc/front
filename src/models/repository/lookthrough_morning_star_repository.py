from sqlalchemy.orm import Session
from typing import List, Optional
from src.models import LookThroughMorningStar   
from src.extensions import db
from flask import current_app

class LookThroughMorningStarRepository:
    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session
        current_app.logger.info("LookThroughMorningStarRepository inicializado con la sesión proporcionada.")


    def historify(self, hist_id: int) -> None:
        try:
            sql = """
                INSERT INTO look_through_morning_star_his (
                    id, created_date, date_ms, holding_currency, holding_isin,
                    holding_market_value, holding_maturity_date, holding_sector,
                    holding_security_name, holding_type, holding_weighting,
                    isin_original_fund, modified_date, historical_id
                )
                SELECT id, created_date, date_ms, holding_currency, holding_isin,
                    holding_market_value, holding_maturity_date, holding_sector,
                    holding_security_name, holding_type, holding_weighting,
                    isin_original_fund, modified_date, :hist_id
                FROM look_through_morning_star
            """
            self.session.execute(sql, {'hist_id': hist_id})
            self.session.commit()
            current_app.logger.info("Historificación completada con éxito - LookThroughMorningStarRepository.")
        except Exception as e:
            current_app.logger.error("Error al historificar LookThroughMorningStarRepository: %s", e)
            self.session.rollback() 

    def save_all_stateless(self, morning_star_data: List[LookThroughMorningStar], batch_size: int = 1000) -> None:
        try:
            current_app.logger.info("Iniciando el proceso de guardado de datos de MorningStar en lotes de tamaño %d.", batch_size)
            for i in range(0, len(morning_star_data), batch_size):
                batch = morning_star_data[i:i + batch_size]
                size = len(batch) 
                self.session.bulk_save_objects(batch)
                # Commit solo si el batch no está vacío
                if size > 0:
                    self.session.commit()
                    current_app.logger.info("Lote guardado exitosamente. Total guardados hasta ahora: %d", i + size)
                else:
                    current_app.logger.warning("El lote está vacío. No se realizará el commit.")
        except Exception as e:
            current_app.logger.error("Error al guardar los datos de MorningStar: %s", e)
            self.session.rollback() 
