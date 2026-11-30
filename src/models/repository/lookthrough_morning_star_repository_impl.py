import os
from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import scoped_session
from src.models import StatelessMorningStar, LookThroughMorningStar  # You need to define these
import logging
from src.extensions import db
from flask import current_app

class LookThroughMorningStarRepositoryImpl:
    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session
        self.batch_size = int(os.getenv("BATCH_SIZE_MORNINGSTAR", "500000"))
        current_app.logger.info("LookThroughMorningStarRepositoryImpl inicializado. Tamaño de lote: %d", self.batch_size)


    def save_all_stateless(self, morning_star_data: List[LookThroughMorningStar]) -> None:
        session = self.session_factory()
        connection = session.connection()
        stateless_session = scoped_session(self.session_factory)

        try:
            while morning_star_data:
                sublist = morning_star_data[:self.batch_size]
                size = len(sublist)

                current_app.logger.info("Iniciando guardado de %d MorningStar (%d restantes)", size, len(morning_star_data))
                objects_to_insert = []
                for item in sublist:
                    if item.id is None:
                        stateless = StatelessMorningStar.from_lookthrough(item)
                        stateless.created_date = datetime.now()
                        objects_to_insert.append(stateless)

                if objects_to_insert:
                    stateless_session.bulk_save_objects(objects_to_insert)
                    stateless_session.commit()

                current_app.logger.info("Guardados %d MorningStar exitosamente", size)

                # Clear processed items
                del morning_star_data[:size]

        except Exception as e:
            current_app.logger.error("Error al guardar datos de MorningStar: %s", e)
            stateless_session.rollback()  # Realiza rollback en caso de error
        finally:
            stateless_session.remove() 
