from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from src.models.notice import Notice
from src.extensions import db
from flask import current_app


class NoticeRepository:
    def __init__(self, session: Optional[Session] = None):
        self.session = session or db.session

    def find_by_contract_id(self, contract_id: int) -> List[Notice]:
        return self.session.query(Notice).filter(
            Notice.contract_id == contract_id
        ).all()

    def find_distinct_by_name_like_ignore_case(self, text_search: str) -> List[Notice]:
        return self.session.query(Notice).filter(
            func.lower(Notice.name).like(func.lower(f"%{text_search}%"))
        ).distinct().order_by(Notice.name).all()

    def historify(self, hist_id: int) -> None:
        sql = text("""
            INSERT INTO notice_his (
                id, created_date, date, description, modified_date,
                name, contract_id, historical_id
            )
            SELECT
                id, created_date, date, description, modified_date,
                name, contract_id, :hist_id
            FROM notice
        """)
        self.session.execute(sql, {'hist_id': hist_id})
        self.session.commit()

    def count_by_contract_id(self, contract_id: int) -> int:
        return self.session.query(func.count(Notice.id)).filter(
            Notice.contract_id == contract_id
        ).scalar()
    
    def obtener_avisos(self) -> List[Notice]:
        try:
            avisos = self.session.query(Notice).order_by(Notice.date.desc(), Notice.name).all()
            return avisos
        except Exception as e:
            current_app.logger.error(f"Error fetching contract details: {e}")
            return None
