from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text
from src.models.client_collateral import ClientCollateral
from src.models.collateral import Collateral
from src.models.client import Client
from src.models.constants.document_type import DocumentType
from src.models.constants.collateral_type import CollateralType
from src.models.constants.intervention_type import InterventionType

from src.extensions import db
import pandas as pd
from flask import current_app


class ClientCollateralRepository:
    def __init__(self, session: Optional[Session] = None):
        self.session = session or db.session
        current_app.logger.info("ClientCollateralRepository inicializado con la sesión proporcionada.")

    def find_by_client_id(self, client_id: int) -> List[ClientCollateral]:
        try:
            current_app.logger.info("Buscando colaterales para el cliente con ID: %d", client_id)
            colaterals = self.session.query(ClientCollateral).filter(
            ClientCollateral.client_id == client_id).all()
            current_app.logger.info("Se encontraron %d colaterales para el cliente ID: %d", len(colaterals), client_id)
            return colaterals
        except Exception as e:
            current_app.logger.error("Error al buscar colaterales por cliente ID: %d - %s", client_id, e)
            return []

    def find_by_collateral_id(self, collateral_id: int) -> List[ClientCollateral]:
        try:
            current_app.logger.info("Buscando colaterales con ID: %d", collateral_id)
            colaterals = self.session.query(ClientCollateral).filter(
                            ClientCollateral.collateral_id == collateral_id).all()
            current_app.logger.info("Se encontraron %d colaterales con ID: %d", len(colaterals), collateral_id)
            return colaterals
        except Exception as e:
            current_app.logger.error("Error al buscar colaterales por ID: %d - %s", collateral_id, e)
            return []
        
    def find_info_by_collateral_id(self, collateral_id: int) -> List[ClientCollateral]:
        try:
            current_app.logger.info("Buscando colaterales con ID: %d", collateral_id)
            colaterals = self.session.query(ClientCollateral, Client, DocumentType, InterventionType
                                            ).outerjoin(Client, ClientCollateral.client_id == Client.id
                                            ).outerjoin(DocumentType, Client.document_type_id == DocumentType.id
                                            ).outerjoin(InterventionType, ClientCollateral.intervention_type_id == InterventionType.id
                                                        ).filter(ClientCollateral.collateral_id == collateral_id).all()
            
            current_app.logger.info("Se encontraron %d colaterales con ID: %d", len(colaterals), collateral_id)
            return colaterals
        except Exception as e:
            current_app.logger.error("Error al buscar colaterales por ID: %d - %s", collateral_id, e)
            return []
        

    def find_by_collateral_id_intervention(self, collateral_id: int) -> List[ClientCollateral]:
        try:
            current_app.logger.info("Buscando colaterales con ID: %d y sus tipos de intervención.", collateral_id)
            colaterals = self.session.query(ClientCollateral,InterventionType
                                ).join(
                                      InterventionType, ClientCollateral.intervention_type_id==InterventionType.id
                                ).filter(
            ClientCollateral.collateral_id == collateral_id).all()
            current_app.logger.info("Se encontraron %d colaterales con intervención para ID: %d", len(colaterals), collateral_id)
            return colaterals
        except Exception as e:
            current_app.logger.error("Error al buscar colaterales con intervención por ID: %d - %s", collateral_id, e)
            return []
    
    def find_by_client_code_and_collateral_code(self, client_code: str, collateral_code: str) -> Optional[ClientCollateral]:
        try:
            current_app.logger.info("Buscando colateral para el cliente con código: %s y colateral código: %s", client_code, collateral_code)
            colateral = self.session.query(ClientCollateral).filter(
            ClientCollateral.client.has(code=client_code),
            ClientCollateral.collateral.has(code=collateral_code)).first()
            return colateral
        except Exception as e:
            current_app.logger.error("Error al buscar colateral por códigos (cliente: %s, colateral: %s) - %s", client_code, collateral_code, e)
            return None
    
    def find_by_client_colateral_info(self, client_id: str)-> pd.DataFrame:
        try:
            current_app.logger.info("Obteniendo información de colaterales para el cliente con ID: %s", client_id)
            colaterals = self.session.query(
                ClientCollateral, Collateral, CollateralType, InterventionType
                ).join(
                    InterventionType, ClientCollateral.intervention_type_id==InterventionType.id
                ).join(
                    Collateral, ClientCollateral.collateral_id==Collateral.id
                ).join(
                    CollateralType, Collateral.type_id==CollateralType.id
                ).filter(
                    ClientCollateral.client_id==client_id
                ).all()
            colaterals_data = [{
                'collat_code': collateral.code,
                'intervention_type_name': intervention_type.name,
                'tipo_colateral':collateral_type.name,
                'external':collateral.is_external
            } for client_collateral_type, collateral, collateral_type, intervention_type in colaterals]
            # Crea un DataFrame usando la lista de diccionarios
            df = pd.DataFrame(colaterals_data)
            current_app.logger.info("Se obtuvieron %d colaterales para el cliente con ID: %s", len(colaterals_data), client_id)
            return df
        except Exception as e:
            current_app.logger.error("Error al obtener información de colaterales para el cliente ID: %s - %s", client_id, e)
            return pd.DataFrame()
    
    def historify(self, hist_id: int) -> None:
        try:
            current_app.logger.info("Historificando colaterales con ID histórico: %d", hist_id)
            sql = text("""
                INSERT INTO client_collateral_his (
                    client_id, collateral_id, created_date, modified_date,
                    intervention_type_id, historical_id
                )
                SELECT
                    client_id, collateral_id, created_date, modified_date,
                    intervention_type_id, :histId
                FROM client_collateral""")
            self.session.execute(sql, {"histId": hist_id})
            self.session.commit()
            current_app.logger.info("Historificación completada con éxito.")
        except Exception as e:
            current_app.logger.error("Error al historificar colaterales: %s", e)
            self.session.rollback() 
