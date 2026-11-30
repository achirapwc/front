

from datetime import datetime, timezone
from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import inspect
from sqlalchemy.exc import SQLAlchemyError
from src.models.generic_data import GenericData
from src.models.prmt_haircut import PrmtHaircut

from src.models.stateless.stateless_haircut import StatelessHaircut 
from src.extensions import db
from typing import Optional
import logging
from flask import current_app

logger = logging.getLogger(__name__)

class HaircutRepositoryImpl:

    def __init__(self, session: Optional[Session]):
        self.session = session if session else db.session

    def save_all_stateless(self, haircut_data: List[PrmtHaircut], batch_size: int) -> None:
        try:
            while haircut_data:
                batch = haircut_data[:batch_size]
                current_app.logger.info(f"Start save {len(batch)} haircut ({len(haircut_data)} remaining)")
                for haircut in batch:
                    if haircut.id is None:
                        stateless_haircut: StatelessHaircut = StatelessHaircut.from_prmt_haircut(haircut)
                        stateless_haircut.created_date = datetime.now(timezone.utc)
                        # Insert using session (simulate stateless insert)
                        self.session.add(stateless_haircut)
                self.session.flush()
                self.session.commit()
                current_app.logger.info(f"Finished save {len(batch)} haircut")
                del haircut_data[:batch_size]
        except SQLAlchemyError as e:
            current_app.logger.error(f"Error during save_all_stateless: {e}")
            self.session.rollback()
            raise

    def delete_all_stateless(self, haircut_data: List[GenericData], batch_size: int) -> None:
        try:
            while haircut_data:
                batch = haircut_data[:batch_size]
                current_app.logger.info(f"Start delete {len(batch)} haircut ({len(haircut_data)} remaining)")
                for data in batch:
                    # Delete by primary key using a stub object
                    stub = PrmtHaircut(id=data.id)
                    self.session.delete(stub)
                self.session.flush()
                self.session.commit()
                current_app.logger.info(f"Finished delete {len(batch)} haircut")
                del haircut_data[:batch_size]
        except SQLAlchemyError as e:
            current_app.logger.error(f"Error during delete_all_stateless: {e}")
            self.session.rollback()
            raise

    def update_all_stateless(self, haircut_data: List[PrmtHaircut], batch_size: int) -> None:
        try:
            while haircut_data:
                batch = haircut_data[:batch_size]
                current_app.logger.info(f"Start update {len(batch)} haircut ({len(haircut_data)} remaining)")
                for haircut in batch:
                    # Stateless update: merge updates or direct update
                    self.session.merge(haircut)
                self.session.flush()
                self.session.commit()
                current_app.logger.info(f"Finished update {len(batch)} haircut")
                del haircut_data[:batch_size]
        except SQLAlchemyError as e:
            current_app.logger.error(f"Error during update_all_stateless: {e}")
            self.session.rollback()
            raise
