from datetime import datetime, date
from sqlalchemy import Column, Integer, Float, ForeignKey, DateTime, Date, UniqueConstraint, String, Boolean, func
from sqlalchemy.orm import relationship

from src.extensions import db

class OutstandingBalance(db.Model):
    __tablename__ = 'outstanding_balance'

    id = Column(Integer, primary_key=True)
    outstanding_balance = Column(Float)
    created_date = Column(Date)
    balance_date = Column(Date)
    modified_date = Column(Date)
    contract_id = Column(db.BigInteger, ForeignKey('contract.id', name='CONTRACT_ID_FK'))
    contract = relationship("Contract",  backref="pledged_assets")

    def __init__(
        self,
        outstanding_balance: float = None,
        balance_date: date = None,
        contract_id: int = None,
        created_date: date = None,
        modified_date: date = None,
    ):
        self.outstanding_balance = outstanding_balance
        self.balance_date = balance_date or date.today()
        self.contract_id = contract_id
        self.created_date = created_date or date.today()
        self.modified_date = modified_date or date.today()

def __repr__(self):
    return (
        f"<OutstandingBalance("
        f"id={self.id}, "
        f"outstanding_balance={self.outstanding_balance}, "
        f"balance_date={self.balance_date}, "
        f"contract_id={self.contract_id}"
        f")>"
    )