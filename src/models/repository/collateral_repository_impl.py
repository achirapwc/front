from typing import List, Optional, Any
from sqlalchemy.orm import Session
from sqlalchemy import func, or_, and_, asc, desc
from sqlalchemy.sql.elements import BinaryExpression
from sqlalchemy.sql import text
from sqlalchemy.orm.query import Query
from math import ceil

from src.models.collateral import Collateral
from src.models.constants.collateral_type import CollateralType
from src.models.dto.advanced_search_dto import AdvancedSearchDTO
from src.models.enums.order_type import OrderType
from src.extensions import db
from flask import current_app

from flask import current_app

class CollateralRepositoryImpl:

    def __init__(self, session: Optional[Session], collateral_type_repo):
        self.session = session if session else db.session
        self.collateral_type_repo = collateral_type_repo
        current_app.logger.info("Inicializada CollateralRepositoryImpl con sesión: %s", self.session)

    def find_collaterals_by_advanced_search(
        self,
        advanced_search_dto: AdvancedSearchDTO,
        page_number: int,
        page_size: int
    ):
        current_app.logger.info("Iniciando búsqueda avanzada de colaterales. Página: %d, Tamaño de página: %d", page_number, page_size)
        try:
            query = self.session.query(Collateral)
            predicates = self._add_predicates(query, advanced_search_dto.filters)

            # Apply predicates (filters)
            if predicates:
                current_app.logger.info("Aplicando filtros: %s", predicates)
                query = query.filter(*predicates)

            # Apply ordering
            order = self._add_order_field(advanced_search_dto.order, advanced_search_dto.order_by)
            if order is not None:
                current_app.logger.info("Ordenando resultados por %s", advanced_search_dto.order_by)
                query = query.order_by(order)

            # Get total count for pagination
            total_count = query.with_entities(func.count(Collateral.id)).scalar()
            current_app.logger.info("Total de colaterales encontrados: %d", total_count)

            # Apply pagination
            offset = page_number * page_size
            results = query.offset(offset).limit(page_size).all()
            current_app.logger.info("Resultados obtenidos: %d colaterales.", len(results))

            return {
                "results": results,
                "page_number": page_number,
                "page_size": page_size,
                "total_count": total_count,
                "total_pages": ceil(total_count / page_size) if page_size else 1,
            }
        except Exception as e:
            current_app.logger.exception("Error durante la búsqueda avanzada de colaterales: %s", str(e))
            return None

    def _add_predicates(self, query: Query, filters: List[Any]) -> List[BinaryExpression]:
        current_app.logger.info("Añadiendo predicados a la consulta.")
        predicates = []

        for filter_ in filters:
            current_app.logger.info("Procesando filtro: %s", filter_)
            if filter_.data_type == "DATERANGE":
                # Implement date range filtering if needed
                current_app.logger.info("Filtrado por rango de fechas.")
                continue
            elif filter_.data_type == "MENU":
                if filter_.data:
                    collateral_types = self.collateral_type_repo.find_all()
                    current_app.logger.info("Encontrados tipos de colateral para filtrar: %s", collateral_types)
                    valid_types = [ct for ct in collateral_types if any(ct.name.lower() == val.lower() for val in filter_.data)]
                    if valid_types:
                        current_app.logger.info("Filtrando por cadena en el campo: %s", filter_.label)
                        predicates.append(CollateralType.name.in_([ct.name for ct in valid_types]))
            elif filter_.data_type == "STRING":
                if filter_.data:
                    val = filter_.data[0].lower()
                    field = getattr(Collateral, filter_.label, None)
                    if field is not None:
                        predicates.append(field.ilike(f"%{val}%"))
                        current_app.logger.info("Añadido predicado STRING: %s contiene '%s'", filter_.label, val)

        return predicates

    def _add_order_field(self, order_type: OrderType, order_by: str):
        field = getattr(Collateral, order_by, None)
        if field is None:
            current_app.logger.warning("Campo de orden no existe: %s", order_by)
            return None

        current_app.logger.info("Ordenando por campo: %s, Tipo de orden: %s", order_by, order_type)
        if order_type == OrderType.ASC:
            return asc(field)
        else:
            return desc(field)
