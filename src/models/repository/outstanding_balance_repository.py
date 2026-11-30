from sqlalchemy import Column, Integer, Float, Date, ForeignKey, text
from sqlalchemy.orm import relationship, Session
from sqlalchemy.ext.declarative import declarative_base
from datetime import date
from typing import List, Optional
from src.extensions import db
from flask import current_app

from src.models.outstanding_balance import OutstandingBalance

class OutstandingBalanceRepository:
    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session
        current_app.logger.info("OutstandingBalanceRepository inicializado con la sesión proporcionada.")


    def find_by_contract_id(self, contract_id: int) -> List[OutstandingBalance]:
        try:
            current_app.logger.info("Buscando saldos pendientes por ID de contrato: %d", contract_id)
            balances = self.session.query(OutstandingBalance).filter_by(contract_id=contract_id).all()
            current_app.logger.info("Se encontraron %d saldos pendientes para el contrato ID: %d", len(balances), contract_id)
            return balances
        except Exception as e:
            current_app.logger.error("Error al buscar saldos pendientes por contrato ID %d: %s", contract_id, e)
            return []

    def find_all_generic_data(self):
        try:
            current_app.logger.info("Consultando todos los datos generales de saldos pendientes.")
            results = self.session.query(
            OutstandingBalance.contract_id.label('id'),
            OutstandingBalance.balance_date.label('data')
            ).all()
            current_app.logger.info("Se encontraron %d datos generales de saldos pendientes.", len(results))
            return results
        except Exception as e:
            current_app.logger.error("Error al obtener datos generales de saldos pendientes: %s", e)
            return []

    def historify(self, hist_id: int, close_date: date):
        try:
            query = text("""
                INSERT INTO outstanding_balance_his 
                (id, outstanding_balance, created_date, balance_date, modified_date, contract_id, historical_id)
                SELECT id, outstanding_balance, created_date, balance_date, modified_date, contract_id, :hist_id
                FROM outstanding_balance ob1
                WHERE balance_date = (
                    SELECT MAX(balance_date) 
                    FROM outstanding_balance ob2  
                    WHERE ob2.contract_id = ob1.contract_id AND balance_date <= :close_date 
                    GROUP BY contract_id
                )
            """)
            self.session.execute(query, {'hist_id': hist_id, 'close_date': close_date})
            self.session.commit()
        except Exception as e:
            current_app.logger.error("Error al historificar saldos pendientes: %s", e)
            self.session.rollback()

    def save_all(self, entities: List[OutstandingBalance]):
        try:
            current_app.logger.info("Guardando %d saldos pendientes.", len(entities))
            self.session.add_all(entities)
            self.session.commit()
            current_app.logger.info("Se guardaron exitosamente los saldos pendientes.")
        except Exception as e:
            current_app.logger.error("Error al guardar saldos pendientes: %s", e)
            self.session.rollback() 

            
    def save(self, entity: OutstandingBalance) -> OutstandingBalance:

        existing = (
            self.session.query(OutstandingBalance)
            .filter(
                OutstandingBalance.contract_id == entity.contract_id,
                OutstandingBalance.balance_date == entity.balance_date
            )
            .one_or_none()
        )

        if existing:
            existing.outstanding_balance = entity.outstanding_balance
            existing.created_date = entity.created_date
            existing.modified_date = entity.modified_date

            self.session.commit()
            return existing

        else:
            self.session.add(entity)
            self.session.commit()
            return entity