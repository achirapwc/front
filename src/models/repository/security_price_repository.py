from sqlalchemy.orm import Session
from sqlalchemy import update, text, func
from sqlalchemy.future import select
from typing import List, Optional, Set
from src.models.security_price import SecurityPrice
from src.models.generic_relation_data import GenericRelationData
from datetime import date
from src.extensions import db
from flask import current_app


class SecurityPriceRepository:
    def __init__(self, session: Session):
        self.session = session if session else db.session
        current_app.logger.info("SecurityPriceRepository inicializado con la sesión proporcionada.")

    def find_by_account_detail_id(self, id_: int) -> List[SecurityPrice]:
        current_app.logger.info("Buscando precios de seguridad por ID de detalle de cuenta: %d", id_)
        try:
            results = self.session.query(SecurityPrice).filter(SecurityPrice.account_detail_id == id_).all()
            current_app.logger.info("Se encontraron %d precios de seguridad para el ID de detalle de cuenta: %d", len(results), id_)
            return results
        except Exception as e:
            current_app.logger.error("Error al buscar precios de seguridad por account_detail_id %d: %s", id_, e)
            return []

    def find_first_by_account_detail_id_order_by_date_desc(self, id_: int) -> Optional[SecurityPrice]:
        current_app.logger.info("Buscando el primer precio por ID de detalle de cuenta: %d", id_)
        try:
            result = (
            self.session.query(SecurityPrice)
            .filter(SecurityPrice.account_detail_id == id_)
            .order_by(SecurityPrice.date_valuation.desc())
            .first()
            )
            if result:
                current_app.logger.info("Se encontró el precio: %s", result)
            else:
                current_app.logger.warning("No se encontró ningún precio para el account_detail_id: %d", id_)
            return result
        except Exception as e:
            current_app.logger.error("Error al buscar el primer precio por account_detail_id %d: %s", id_, e)
            return None

    def find_by_account_detail_id_and_date(self, id_: int, date_: date) -> Optional[SecurityPrice]:
        current_app.logger.info("Buscando precio por ID de detalle de cuenta: %d y fecha: %s", id_, date_)
        try:
            result = (
            self.session.query(SecurityPrice)
            .filter(SecurityPrice.account_detail_id == id_, SecurityPrice.date_valuation == date_)
            .one_or_none()
            )
            if result:
                current_app.logger.info("Se encontró el precio: %s", result)
            else:
                current_app.logger.warning("No se encontró ningún precio para account_detail_id: %d y fecha: %s", id_, date_)
            return result
        except Exception as e:
            current_app.logger.error("Error al buscar precio por account_detail_id %d y fecha %s: %s", id_, date_, e)
            return None

    def find_all_generic_relation_data_by_dates(self, dates: Set[date]) -> List[GenericRelationData]:
        try:
            current_app.logger.info("Consultando datos de relación genéricos por fechas: %s", dates)
            stmt = select(
                SecurityPrice.account_detail_id.label("id_parent"),
                SecurityPrice.id.label("id_child"),
                SecurityPrice.date_valuation.label("data")
            ).where(SecurityPrice.date_valuation.in_(dates))

            results = self.session.execute(stmt).all()
            current_app.logger.info("Se encontraron %d registros de datos de relación genéricos para las fechas dadas.", len(results))
            return results
        except Exception as e:
            current_app.logger.error("Error al obtener datos de relación genéricos por fechas: %s", e)
            return []

    def find_all_generic_relation_data_by_dates_and_account_detail_ids(
        self, dates: Set[date], account_detail_ids_validated: List[int]
    ) -> List[GenericRelationData]:
        try:
            current_app.logger.info("Consultando datos de relación genéricos por fechas: %s y IDs de detalle de cuenta: %s", dates, account_detail_ids_validated)
            stmt = select(
                SecurityPrice.account_detail_id.label("id_parent"),
                SecurityPrice.id.label("id_child"),
                SecurityPrice.date_valuation.label("data")
            ).where(
                SecurityPrice.date_valuation.in_(dates),
                SecurityPrice.account_detail_id.in_(account_detail_ids_validated)
            )

            results = self.session.execute(stmt).all()
            current_app.logger.info("Se encontraron %d registros de datos de relación genéricos para fechas y IDs dados.", len(results))
            return results
        except Exception as e:
            current_app.logger.error("Error al obtener datos de relación genéricos por fechas y account_detail_ids: %s", e)
            return []

    def update_to_zero_by_is_external(self, is_external: bool):
        try:
            current_app.logger.info("Actualizando valores de valoración a 0 para los activos externos: %s", is_external)
            sql = text("""
                UPDATE security_price
                SET valuation = 0.0, modified_date = CURRENT_TIMESTAMP
                WHERE account_detail_id IN (
                    SELECT ac.id FROM account_detail ac
                    INNER JOIN collateral c ON ac.collateral_id = c.id
                    WHERE c.is_external = :is_external
                )
                AND valuation <> 0.0
            """)
            self.session.execute(sql, {"is_external": is_external})
            self.session.commit()
            current_app.logger.info("Actualización completada exitosamente para activos externos: %s", is_external)
        except Exception as e:
            current_app.logger.error("Error al actualizar valores de valoración para activos externos: %s", e)
            self.session.rollback() 

    def historify(self, hist_id: int):
        try:
            sql = text("""
                INSERT INTO security_price_his (
                    id, created_date, date, modified_date, valuation,
                    account_detail_id, historical_id
                )
                SELECT id, created_date, date, modified_date, valuation,
                    account_detail_id, :hist_id
                FROM security_price
            """)
            self.session.execute(sql, {"hist_id": hist_id})
            self.session.commit()
        except Exception as e:
            current_app.logger.error("Error al historificar precios: %s", e)
            self.session.rollback()