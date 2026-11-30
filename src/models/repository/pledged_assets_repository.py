from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Optional
from src.models.pledged_assets import PledgedAssets
from src.extensions import db
from flask import current_app

class PledgedAssetsRepository:
    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session
        current_app.logger.info("PledgedAssetsRepository inicializado con la sesión proporcionada.")

    def find_by_account_detail_id(self, account_detail_id: int) -> List[PledgedAssets]:
        current_app.logger.info("Buscando activos pignorados por ID de detalle de cuenta: %d", account_detail_id)
        try:
            results = (
            self.session.query(PledgedAssets)
            .filter(PledgedAssets.account_detail_id == account_detail_id)
            .all()
            )
            current_app.logger.info("Se encontraron %d activos pignorados para el ID de detalle de cuenta: %d", len(results), account_detail_id)
            return results
        except Exception as e:
            current_app.logger.error("Error al buscar activos pignorados por account_detail_id %d: %s", account_detail_id, e)
            return []

    def find_by_guarantee_id(self, guarantee_id: int) -> List[PledgedAssets]:
        current_app.logger.info("Buscando activos pignorados por ID de garantía: %d", guarantee_id)
        try:
            results = (
            self.session.query(PledgedAssets)
            .filter(PledgedAssets.guarantee_id == guarantee_id)
            .all()
            )
            current_app.logger.info("Se encontraron %d activos pignorados para el ID de garantía: %d", len(results), guarantee_id)
            return results
        except Exception as e:
            current_app.logger.error("Error al buscar activos pignorados por guarantee_id %d: %s", guarantee_id, e)
            return []

    def find_by_account_detail_id_and_guarantee_id(
        self, account_detail_id: int, guarantee_id: int
    ) -> Optional[PledgedAssets]:
        current_app.logger.info("Buscando activos pignorados por ID de detalle de cuenta: %d y ID de garantía: %d", account_detail_id, guarantee_id)
        try:
            asset = (
            self.session.query(PledgedAssets)
            .filter(
                PledgedAssets.account_detail_id == account_detail_id,
                PledgedAssets.guarantee_id == guarantee_id,
            )
            .one_or_none()
            )
            if asset:
                current_app.logger.info("Activos pignorados encontrados: %s", asset)
            else:
                current_app.logger.warning("No se encontró activo pignorados para el ID de detalle de cuenta: %d y ID de garantía: %d", account_detail_id, guarantee_id)
            return asset
        except Exception as e:
            current_app.logger.error("Error al buscar activos pignorados por account_detail_id %d y guarantee_id %d: %s", account_detail_id, guarantee_id, e)
            return None

    def historify(self, hist_id: int) -> None:
        try:
            sql = text("""
                INSERT INTO pledged_assets_his (
                    id, created_date, modified_date, quantity,
                    account_detail_id, guarantee_id, historical_id
                )
                SELECT 
                    id, created_date, modified_date, quantity,
                    account_detail_id, guarantee_id, :hist_id
                FROM pledged_assets
            """)
            self.session.execute(sql, {'hist_id': hist_id})
            self.session.commit()
        except Exception as e:
            current_app.logger.error("Error al historificar activos pignorados: %s", e)
            self.session.rollback() 