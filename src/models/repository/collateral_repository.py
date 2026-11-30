from typing import Optional, List, Set, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import text, or_
from src.models.collateral import Collateral
from src.models.contract import Contract
from src.models.guarantee import Guarantee
from src.models.generic_data import GenericData
from src.models.constants.collateral_type import CollateralType
from src.models.constants.asset_type import AssetType
from src.models.client_collateral import ClientCollateral
from src.models.client_contract import ClientContract
from src.models.constants.intervention_type import InterventionType
from src.models.constants.guarantee_type import GuaranteeType
from src.models.constants.risky_product import RiskyProduct
from src.models.constants.valuation_type import ValuationType
from src.models.constants.asset_type import AssetType

from src.extensions import db

from flask import current_app

import math

class CollateralRepository:
    def __init__(self, session: Optional[Session] = None):
        self.session = session or db.session
        current_app.logger.info("CollateralRepository inicializado con sesión: %s", self.session)

    def find_by_id(self, collateral_id: int) -> Optional[Collateral]:
        current_app.logger.info("Buscando colateral con ID: %d", collateral_id)
        try:
            collateral = self.session.get(Collateral, collateral_id)
            if collateral:
                current_app.logger.info("Colateral encontrado: %s", collateral.code)
            else:
                current_app.logger.warning("No se encontró colateral con ID: %d", collateral_id)
            return collateral
        except Exception as e:
            current_app.logger.exception("Error al buscar colateral por ID: %s", str(e))
            return None
    
    def find_all(self, pagination=None) -> List[Collateral]:
        current_app.logger.info("Buscando todos los colaterales.")
        try:
            query = self.session.query(Collateral, CollateralType).join(CollateralType, Collateral.type_id == CollateralType.id).order_by(Collateral.code)
            if pagination:
                if hasattr(pagination, 'offset'):
                    current_app.logger.info("Aplicando paginación con offset: %d", pagination.offset)
                    query = query.offset(pagination.offset)
                if hasattr(pagination, 'limit'):
                    current_app.logger.info("Aplicando paginación con limit: %d", pagination.limit)
                    query = query.limit(pagination.limit)
            results = query.all()
            current_app.logger.info("Colaterales encontrados: %d registros.", len(results))
            return results
        except Exception as e:
            current_app.logger.exception("Error al buscar todos los colaterales: %s", str(e))
            return []

    def find_collaterals_by_advanced_search(self, pagination=None) -> List[Collateral]:
        current_app.logger.info("Iniciando búsqueda avanzada de colaterales.")
        # Stub for now, should apply filters later
        query = self.session.query(Collateral)
        if pagination:
            if hasattr(pagination, 'offset'):
                query = query.offset(pagination.offset)
            if hasattr(pagination, 'limit'):
                query = query.limit(pagination.limit)
        return query.all()

    def find_all_codes(self) -> List[str]:
        current_app.logger.info("Buscando todos los códigos de colateral.")
        result = self.session.query(Collateral.code).all()
        return [code for (code,) in result]

    def find_all_generic_data(self) -> List[GenericData]:
        current_app.logger.info("Buscando todos los datos genéricos de colaterales.")
        sql = text("SELECT c.id AS id, c.code AS data FROM collateral c")
        result = self.session.execute(sql)
        return [GenericData(id=row.id, data=row.data) for row in result]

    def find_by_is_external_true(self) -> List[Collateral]:
        current_app.logger.info("Buscando colaterales externos.")
        return self.session.query(Collateral).filter(Collateral.is_external.is_(True)).all()

    def find_all_generic_data_by_collateral_codes(self, collateral_codes_validated: Set[str]) -> List[GenericData]:
        current_app.logger.info("Buscando datos genéricos por códigos de colateral.")
        sql = text("""
            SELECT c.id AS id, c.code AS data
            FROM collateral c
            WHERE c.code IN :codes
        """)
        result = self.session.execute(sql, {"codes": tuple(collateral_codes_validated)})
        return [GenericData(id=row.id, data=row.data) for row in result]

    def find_all_generic_data_by_is_external(self, is_external: bool) -> List[GenericData]:
        current_app.logger.info("Buscando datos genéricos con is_external=%s.", is_external)
        sql = text("""
            SELECT c.id AS id, c.code AS data
            FROM collateral c
            WHERE c.is_external = :is_external
        """)
        result = self.session.execute(sql, {"is_external": is_external})
        return [GenericData(id=row.id, data=row.data) for row in result]

    def find_collateral_by_code(self, collateral_code: str) -> Optional[Collateral]:
         current_app.logger.info("Buscando colateral con codigo: %s", collateral_code)
         query=self.session.query(Collateral, CollateralType
                                  ).join(CollateralType, Collateral.type_id==CollateralType.id
                                  ).filter(Collateral.code == str(collateral_code))
         return query.first()
    
    def find_collateral_valuation_type(self, collateral_code: str)-> Optional[Collateral]:
         current_app.logger.info("Buscando tipo de valuación para colateral con código: %s", collateral_code)
         query=self.session.query(Collateral, ValuationType, AssetType
                                  ).outerjoin(ValuationType, Collateral.valuation_type_id==ValuationType.id
                                  ).outerjoin(AssetType, Collateral.asset_type_id==AssetType.id
                                  ).filter(Collateral.code == str(collateral_code))

         return query.first() 

    def find_collateral_by_code_all(self, collateral_code: str) -> List[Collateral]:
        current_app.logger.info("Buscando todos los colaterales con código: %s", collateral_code)
        return self.session.query(Collateral).filter(Collateral.code == collateral_code).all()
        # return self.session.get(Collateral, collateral_code)

    def find_collateral_by_code_first(self, collateral_code: int) -> Optional[Collateral]:
        current_app.logger.info("Buscando el primer colateral con código: %s", collateral_code)
        return self.session.query(Collateral).filter(Collateral.code == str(collateral_code)).first()
    
    def find_contract_by_collateral_code(self, collateral_id: str) -> List[Tuple]:
 
        query = (
            self.session.query(Contract, InterventionType, RiskyProduct, GuaranteeType)
            .outerjoin(Guarantee, Guarantee.contract_id == Contract.id)
            .outerjoin(Collateral, Collateral.id == Guarantee.collateral_id)
            .outerjoin(ClientContract, ClientContract.contract_id == Contract.id)
            .outerjoin(ClientCollateral, (ClientCollateral.client_id == ClientContract.client_id) &
                                (ClientCollateral.collateral_id == Collateral.id))
            .outerjoin(InterventionType, InterventionType.id == ClientContract.intervention_type_id)
            .outerjoin(RiskyProduct, RiskyProduct.id == Contract.risky_product_id)
            .outerjoin(GuaranteeType, GuaranteeType.id == Contract.guarantee_type_id)
            .filter(Collateral.id == collateral_id)
        )
        # los de client_contract y client_collateral son outer
        return query.all()

    def delete(self, colateral: Collateral) -> None:
        try:
            if isinstance(colateral, list):
                current_app.logger.info("Eliminando lista de colaterales.")
                for col in colateral:
                    current_app.logger.info("Eliminando colateral con código: %s", col.code)
                    self.session.delete(col)
            else:
                current_app.logger.info("Eliminando colateral con código: %s", colateral.code)
                self.session.delete(colateral)
            self.session.commit()
            current_app.logger.info("Colaterales eliminados correctamente.")
        except Exception as e:
            current_app.logger.exception("Error al eliminar colateral: %s", str(e))

    def historify(self, hist_id: int) -> None:
        current_app.logger.info("Iniciando historificación de colaterales con histórico ID: %d", hist_id)
        try:
            sql = text("""
                INSERT INTO collateral_his (
                    id,address,appraisal_date,appraisal_value,book,
                    cadastral_reference,code,comment,country,created_date,current_account,door,
                    expiry_date_of_the_pledge,finca,floor,foil,idufir,is_external,latitude,length,locality,
                    modified_date,number,pledge_flag,postal_code,province,registration,tome,guarantee_type_id,
                    type_id,asset_type_id,valuation_type_id,haircut,historical_id
                )
                SELECT 
                    id,address,appraisal_date,appraisal_value,book,
                    cadastral_reference,code,comment,country,created_date,current_account,door,
                    expiry_date_of_the_pledge,finca,floor,foil,idufir,is_external,latitude,length,locality,
                    modified_date,number,pledge_flag,postal_code,province,registration,tome,guarantee_type_id,
                    type_id,asset_type_id,valuation_type_id,haircut,
                    :histId AS historical_id
                FROM collateral
            """)
            self.session.execute(sql, {"histId": hist_id})
            self.session.commit()
            current_app.logger.info("Colaterales historificados correctamente, historial ID: %d", hist_id)
        except Exception as e:
            current_app.logger.exception("Error al historificar colaterales: %s", str(e))

    def find_collaterals_paginated(
        self, 
        page_size: int = 10, offset: int = 0, 
        filter = None
    ) -> List[Tuple[Collateral, CollateralType, AssetType]]:
        """
        Devuelve una página de colaterales con su tipo asociado.

        Args:
            page_size (int): número de registros por página.
            offset (int): desplazamiento desde el primer registro.
            filter (str, opcional): texto para filtrar colaterales (por código o campo que elijas).

        Returns:
            List[Tuple[Collateral, CollateralType]]: lista con colateral y su tipo
        """

        if not filter:

            query = (
                self.session.query(Collateral, CollateralType, AssetType)
                .outerjoin(CollateralType, Collateral.type_id == CollateralType.id)
                .outerjoin(AssetType, Collateral.asset_type_id == AssetType.id)
                .order_by(Collateral.code)
                .limit(page_size)
                .offset(offset)
            )

        if filter:

            search_pattern = f"%{filter}%"
            query = (
                self.session.query(Collateral, CollateralType, AssetType)
                .outerjoin(CollateralType, Collateral.type_id == CollateralType.id)
                .outerjoin(AssetType, Collateral.asset_type_id == AssetType.id)
                .where(
                    or_(Collateral.code.like(search_pattern), 
                        CollateralType.name.like(search_pattern), 
                        ))
                .order_by(Collateral.code)
                .limit(page_size)
                .offset(offset)
            )

        return query.all()
    
    def get_total_filtered_collaterals(self, filter=None) -> int: 
        query = (self.session.query(Collateral, CollateralType)
                .outerjoin(CollateralType, Collateral.type_id == CollateralType.id))
        if filter:
            pattern = f"%{filter}%"
            query = query.filter(
                    or_(Collateral.code.like(pattern), 
                        CollateralType.name.like(pattern), 
                        ))
        return query.count()
    
    def get_npages_pagination_collaterals(self, page_size: int = 10, filter=None):
        total = self.get_total_filtered_collaterals(filter)
        return math.ceil(total / page_size) 