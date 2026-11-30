from sqlalchemy.orm import Session
from sqlalchemy import select
from src.models.dto.account_detail_dto import AccountDetailDto
from src.models.collateral import Collateral
from src.models.account_detail import AccountDetail
from src.models.security_price import SecurityPrice
from src.extensions import db
from typing import Optional, List
from flask import current_app


class AccountDetailRepository:
    def __init__(self, session: Optional[Session] = None):
        self.session = session or db.session
        current_app.logger.info("AccountDetailRepository inicializado con la sesión proporcionada.")

    def from_dto(self, dto: AccountDetailDto, collateral: Collateral) -> AccountDetail:
        current_app.logger.info("Creando AccountDetail desde: %s", dto)
        return AccountDetail(
            account_detail_id=dto.id,
            isin=dto.isin,
            description=dto.description,
            number_of_titles=dto.number_of_titles,
            collateral=collateral
        )

    def get_by_collateral_id(self, collateral_id: int) -> List[AccountDetail]:
        try:
            current_app.logger.info("Consultando AccountDetails por collateral_id: %d", collateral_id)
            details = self.session.query(AccountDetail).filter(
                AccountDetail.collateral_id == collateral_id
            ).all()
            current_app.logger.info("Found %d AccountDetails for collateral_id: %d", len(details), collateral_id)
            return details
        except Exception as e:
            current_app.logger.error("Error al buscar AccountDetails por collateral_id: %d - %s", collateral_id, e)
            return []

    def get_by_collateral_isin(self, isin: str) -> List[AccountDetail]:
        try:
            current_app.logger.info("Consultando AccountDetails por ISIN: %s", isin)
            details = self.session.query(AccountDetail).filter(
                AccountDetail.isin == isin
            ).all()
            current_app.logger.info("Found %d AccountDetails for ISIN: %s", len(details), isin)
            return details
        except Exception as e:
            current_app.logger.error("Error al buscar AccountDetails por ISIN: %d - %s", isin, e)
            return []

    def get_security_prices_by_account_id(self, account_id: int) -> List[SecurityPrice]:
        try: 
            current_app.logger.info("Consultando precios por account_id: %d", account_id)
            prices = self.session.query(SecurityPrice).filter(
                SecurityPrice.account_detail_id == account_id
            ).all()
            current_app.logger.info("Found %d SecurityPrices for account_id: %d", len(prices), account_id)
            return prices
        except Exception as e:
            current_app.logger.error("Error al buscar SecurityPrices por account_id: %d - %s", account_id, e)
            return []

    def find_all(self) -> List[AccountDetail]:
        try:
            current_app.logger.info("Consultando todos los AccountDetails.")
            details = self.session.query(AccountDetail).all()
            current_app.logger.info("Encontrados %d AccountDetails en total.", len(details))
            return details
        except Exception as e:
            current_app.logger.error("Error al buscar el total de AccountDetails: %s", e)
            return []