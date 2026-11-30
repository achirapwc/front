from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, or_, asc, desc
from src.models.contract import Contract
from src.models.enums.order_type import OrderType  
from src.models.dto import AdvancedSearchDTO, Filter  
from src.models.constants.risky_product import RiskyProduct
from src.models.constants.guarantee_type import GuaranteeType
from src.models.constants.status import  Status
from dto.advanced_search_dto import AdvancedSearchDTO

from src.extensions import db
from flask import current_app

class ContractRepositoryImpl:

    def __init__(
        self,
        session: Optional[Session] = None,
        risky_product_repo=None,
        guarantee_type_repo=None,
        status_repo=None,
    ):
        self.session = session if session else db.session
        self.risky_product_repo = risky_product_repo
        self.guarantee_type_repo = guarantee_type_repo
        self.status_repo = status_repo
        current_app.logger.info("ContractRepositoryImpl inicializado con la sesión proporcionada.")

    def find_contracts_by_advanced_search(self, advanced_search_dto: AdvancedSearchDTO, pagination):
        try:
            current_app.logger.info("Buscando contratos con los filtros avanzados.")
            query = self.session.query(Contract)

            # Build predicates (filters)
            predicates = self.add_predicates(query, advanced_search_dto.filters)
            if predicates:
                query = query.filter(*predicates)

            # Ordering
            order = self.add_order_field(advanced_search_dto.order, advanced_search_dto.order_by)
            if order is not None:
                query = query.order_by(order)

            # Pagination
            page_size = advanced_search_dto.count or pagination.limit
            page_number = pagination.page if hasattr(pagination, "page") else 0
            offset = page_number * page_size

            total = query.with_entities(func.count(Contract.id)).scalar()

            results = query.offset(offset).limit(page_size).all()

            current_app.logger.info("Consulta de contratos completada. Total encontrados: %d", total)
            # Assuming you have a Page-like class to wrap results, else just return tuple
            return {
                "items": results,
                "total": total,
                "page": page_number,
                "page_size": page_size,
            }
        
        except Exception as e:
            current_app.logger.error("Error al buscar contratos: %s", e)
            return {
                "items": [],
                "total": 0,
                "page": 0,
                "page_size": 0,
            }
        

    def add_predicates(self, query, filter_list: List[Filter]):
        predicates = []
        try:
            for filter_obj in filter_list:
                data = filter_obj.data or []
                label = filter_obj.label

                if filter_obj.data_type == "MENU" and data:
                    if label == "riskyProduct":
                        current_app.logger.info("Filtrando por producto arriesgado: %s", data)
                        values = self._get_static_entities(self.risky_product_repo, data)
                        if values:
                            predicates.append(getattr(Contract, label).in_(values))

                    elif label == "guaranteeType":
                        current_app.logger.info("Filtrando por tipo de garantía: %s", data)
                        values = self._get_static_entities(self.guarantee_type_repo, data)
                        if values:
                            predicates.append(getattr(Contract, label).in_(values))

                    elif label == "status":
                        current_app.logger.info("Filtrando por estado: %s", data)
                        values = self._get_static_entities(self.status_repo, data)
                        if values:
                            predicates.append(getattr(Contract, label).in_(values))

                elif filter_obj.data_type == "STRING" and data:
                    current_app.logger.info("Filtrando por cadena en el campo: %s", label)
                    # case-insensitive like
                    val = f"%{data[0].lower()}%"
                    predicates.append(func.lower(getattr(Contract, label)).like(val))

            return predicates
            
        except Exception as e:
            current_app.logger.error("Error al filtrar contratos: %s", e)
            return []
        

    def _get_static_entities(self, repo, names: List[str]):
        """
        Get list of entities from repo whose name matches any in names (case insensitive)
        """
        if repo is None:
            return []

        try:
            all_entities = repo.find_all()
            matching = [
                e for e in all_entities if any(e.name.lower() == name.lower() for name in names)
            ]
            return matching
        except Exception as e:
            current_app.logger.error("Error al obtener entidades estáticas: %s", e)
            return []
        

    def add_order_field(self, order_type: OrderType, order_value: str):
        try:
            order_col = getattr(Contract, order_value, None)
            if not order_col:
                return None

            if order_type == OrderType.ASC:
                return asc(order_col)
            else:
                return desc(order_col)

        except Exception as e:
            current_app.logger.error("Error al ordenar por campo: %s", e)
            return None
        
        
    def delete(self, contract: Contract) -> None:
        try:
            current_app.logger.info("Eliminando contrato con ID: %d", contract.id)
            self.session.delete(contract)
            self.session.commit()
            current_app.logger.info("Contrato con ID %d eliminado exitosamente", contract.id)
        except Exception as e:
            current_app.logger.error("Error al eliminar contrato ID %d: %s", contract.id, e)
            self.session.rollback() 
