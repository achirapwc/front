from sqlalchemy import UniqueConstraint, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from src.extensions import db

class SecurityPrice(db.Model):
    __tablename__ = 'security_price'
    
    __table_args__ = (
        UniqueConstraint('account_detail_id', 'date', name='ACCOUNT_DETAIL_AND_DATE_UK'),
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    
    created_date = db.Column('createdDate', db.DateTime(timezone=True), server_default=func.now(), nullable=False)
    modified_date = db.Column('modifiedDate', db.DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    account_detail_id = db.Column(db.Integer, ForeignKey('account_detail.id', name='ACCOUNT_DETAIL_ID_FK'), nullable=False)
    account_detail = relationship("AccountDetail", back_populates="securityPrices")
    
    valuation = db.Column(db.Float, nullable=True)
    date = db.Column(db.Date, nullable=True)

    def __init__(self, security_price_dto=None, account_detail=None, date=None, valuation=None):
        if security_price_dto:
            self.account_detail = account_detail
            self.valuation = security_price_dto.valuation
            self.date = security_price_dto.date
        elif date is not None and valuation is not None and account_detail:
            self.date = date
            self.valuation = valuation
            self.account_detail = account_detail
