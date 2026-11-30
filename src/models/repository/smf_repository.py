from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Optional
from src.models.SMF import Smf  
from src.extensions import db
from flask import current_app

class SmfRepository:
    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session
        current_app.logger.info("SmfRepository inicializado con la sesión proporcionada.")

    def find_all(self) -> List[Smf]:
        current_app.logger.info("Consultando todos los SMF.")
        try:
            smf_list = self.session.query(Smf).all()
            current_app.logger.info("Se encontraron %d SMF.", len(smf_list))
            return smf_list
        except Exception as e:
            current_app.logger.error("Error al consultar todos los SMF: %s", e)
            return []

    def find_by_id(self, smf_id: int) -> Smf:
        current_app.logger.info("Buscando SMF por ID: %d", smf_id)
        try:
            smf = self.session.query(Smf).filter(Smf.id == smf_id).first()
            if smf:
                current_app.logger.info("SMF encontrado: %s", smf)
            else:
                current_app.logger.warning("No se encontró SMF con ID: %d", smf_id)
            return smf
        except Exception as e:
            current_app.logger.error("Error al buscar SMF por ID %d: %s", smf_id, e)
            return None

    def save(self, smf: Smf) -> None:
        current_app.logger.info("Guardando SMF: %s", smf)
        try:
            self.session.add(smf)
            self.session.commit()
            current_app.logger.info("SMF guardado exitosamente.")
        except Exception as e:
            current_app.logger.error("Error al guardar SMF: %s", e)
            self.session.rollback() 

    def historify(self, hist_id: int) -> None:
        try:
            sql = text("""
                INSERT INTO smf_his (
                    id, created_date, family_supplier, global_category, guaranteed,
                    isin, issue_date, issuer, market, market_code, maturity_date,
                    mifid_date, mifid_product, modified_date, nominal,
                    product_currency, product_description, product_type, short_name,
                    subfamily_supplier, supplier_category, supplier_type, historical_id
                )
                SELECT 
                    id, created_date, family_supplier, global_category, guaranteed,
                    isin, issue_date, issuer, market, market_code, maturity_date,
                    mifid_date, mifid_product, modified_date, nominal,
                    product_currency, product_description, product_type, short_name,
                    subfamily_supplier, supplier_category, supplier_type, :hist_id
                FROM smf
            """)
            self.session.execute(sql, {"hist_id": hist_id})
            self.session.commit()
            current_app.logger.info("Historificación de SMF completada exitosamente para ID histórico: %d", hist_id)

        except Exception as e:
            current_app.logger.error("Error al historificar SMF: %s", e)
            self.session.rollback()