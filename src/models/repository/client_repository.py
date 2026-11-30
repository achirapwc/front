from src.models.client import Client
from src.extensions import db
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import select, or_, func
from src.models.constants.document_type import DocumentType
from src.models.client_collateral import ClientCollateral   
from src.models.constants.intervention_type import InterventionType
from src.models.constants.currency import Currency
import math
from flask import current_app

class ClientRepository:

    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session

    def find_all(self) -> List[Client]:
        current_app.logger.info("Consultando todos los clientes.")
        clients = self.session.query(Client,DocumentType).join(DocumentType, Client.document_type_id==DocumentType.id).order_by(Client.client_name).all()
        current_app.logger.info("Se encontraron %d clientes.", len(clients))
        return clients
    
    def find_all_by_client(self,client_id) -> List[Client]:
        current_app.logger.info("Consultando todos los datos asociados al cliente con ID: %s", client_id)
        clients = self.session.query(Client,DocumentType, InterventionType
                                ).join(
                                      DocumentType, Client.document_type_id==DocumentType.id
                                ).join(
                                      ClientCollateral, Client.id==ClientCollateral.client_id
                                ).join(
                                    InterventionType, ClientCollateral.intervention_type_id==InterventionType.id
                                ).filter(
                                    Client.id==client_id
                                ).all() 
        current_app.logger.info("Se encontraron %d registros asociados al cliente con ID: %s", len(clients), client_id)
        return clients  
     
    def find_all_by_client_no_int(self,client_id) -> List[Client]:
        current_app.logger.info("Consultando datos del cliente con ID: %s sin datos de intervención.", client_id)
        clients = self.session.query(Client,DocumentType
                                ).join(
                                      DocumentType, Client.document_type_id==DocumentType.id
                                ).filter(
                                    Client.id==client_id
                                ).all()   
        current_app.logger.info("Se encontraron %d registros para el cliente con ID: %s", len(clients), client_id)
        return clients 
    
    def find_client_by_code(self, code: str) -> Optional[Client]:
        current_app.logger.info("Buscando cliente con código: %s", code)
        cliente = self.session.query(Client).filter(Client.code == code).first()
        if cliente:
            current_app.logger.info("Cliente encontrado con código: %s", code)
        else:
            current_app.logger.warning("No se encontró ningún cliente con código: %s", code)
        return cliente
    
    def find_client_by_id(self, client_id: int) -> Optional[Client]:
        current_app.logger.info("Buscando cliente con ID: {client_id}")
        cliente = self.session.get(Client, client_id)
        if cliente:
            current_app.logger.info("Cliente encontrado con ID: {client_id}")
        else:
            current_app.logger.warning("No se encontró ningún cliente con ID: {client_id}")
        return cliente
    
    def find_currency_clientid(self, client_id: int) -> Optional[Client]:
        current_app.logger.info("Buscando cliente con ID: {client_id}")
        query=self.session.query(Client, Currency.description 
                                  ).outerjoin(Currency, Currency.id==Client.currency_id
                                  ).filter(Client.id == client_id)
        return query.first()
    
    def save(self, client: Client) -> Client:
        current_app.logger.info("Guardando cliente con ID: %d", client.id)
        self.session.add(client)
        self.session.commit()
        self.session.refresh(client)
        current_app.logger.info("Cliente con ID: %d guardado exitosamente.", client.id)
        return client
        
    def save_all(self, clients: List[Client]) -> List[Client]:
        current_app.logger.info("Guardando %d clientes.", len(clients))
        self.session.add_all(clients)
        self.session.commit()
        for client in clients:
            self.session.refresh(client)
            current_app.logger.info("Cliente con ID: %d guardado exitosamente.", client.id)
        return clients


    def delete(self, client: Client) -> None:
        current_app.logger.info("Eliminando cliente con ID: %d", client.id)
        self.session.delete(client)
        self.session.commit()
        current_app.logger.info("Cliente con ID: %d eliminado exitosamente.", client.id)


    def find_all_generic_data(session: Session)-> List[Tuple[str, str]]:
        current_app.logger.info("Consultando datos genéricos de clientes.")
        query = select(Client.id.label('id'), Client.code.label('data'))
        result = session.execute(query)
        data = [(row.id, row.data) for row in result]
        current_app.logger.info("Se encontraron %d registros genéricos de clientes.", len(data))
        return data

    


    def find_clients_paginated(
        self, 
        page_size: int = 10, offset: int = 0, 
        filter = None
    ) -> List[Tuple[Client, DocumentType]]:
        """
        Devuelve una página de clientes con su DocumentType asociado.

        Args:
            page_size (int): número de registros por página.
            offset (int): desplazamiento desde el primer registro.

        Returns:
            List[Tuple[Client, DocumentType]]: lista de tuplas (Client, DocumentType)
        """

        if not filter:

            query = (
                self.session.query(Client, DocumentType)
                .join(DocumentType, Client.document_type_id == DocumentType.id)
                .order_by(Client.client_name)
                .limit(page_size)
                .offset(offset)
            )

        if filter:

            search_pattern = f"%{filter}%"
            query = (
                self.session.query(Client, DocumentType)
                .join(DocumentType, Client.document_type_id == DocumentType.id)
                .where(
                    or_(
                        Client.client_name.ilike(search_pattern),
                        Client.first_surname.ilike(search_pattern),
                        Client.document_number.ilike(search_pattern),
                        Client.code.like(search_pattern)
                        ))
                .order_by(Client.client_name)
                .limit(page_size)
                .offset(offset)
            )

        return query.all()
    
    def get_total_filtered_clients(self, filter=None) -> int:
        query = self.session.query(Client)
        if filter:
            pattern = f"%{filter}%"
            query = query.filter(
                or_(
                    Client.client_name.ilike(pattern),
                    Client.first_surname.ilike(pattern),
                    Client.document_number.ilike(pattern),
                    Client.code.like(pattern)
                    ))
        return query.count()

    def get_npages_pagination_clients(self, page_size=10, filter=None):
        total = self.get_total_filtered_clients(filter)
        return math.ceil(total / page_size) 