
from src.extensions import db
from sqlalchemy import Column, String, Float, DateTime, Sequence
from sqlalchemy.sql import func
from typing import Optional
from src.models.prmt_haircut import PrmtHaircut

class StatelessHaircut(db.Model):
    __tablename__ = 'prmtHaircut'

    id = Column(
        db.BigInteger,
        Sequence('prmt_haircut_id_seq', start=1, increment=1),
        primary_key=True
    )

    created_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    modified_date = Column(DateTime(timezone=True), onupdate=func.now())

    isin = Column(String)
    haircut5 = Column(Float)
    haircut10 = Column(Float)
    haircut20 = Column(Float)
    observations = Column(String)
    comment = Column(String)

    def __init__(self, prmt_haircut:Optional[PrmtHaircut]=None, id=None, created_date=None, modified_date=None,
                 isin=None, haircut5=None, haircut10=None, haircut20=None,
                 observations=None, comment=None):
        """
        Supports both:
        - StatelessHaircut(PrmtHaircut prmt_haircut)
        - Full attribute constructor
        """
        if prmt_haircut is not None:
            self.id = prmt_haircut.id
            self.isin = prmt_haircut.isin
            self.haircut5 = prmt_haircut.haircut5
            self.haircut10 = prmt_haircut.haircut10
            self.haircut20 = prmt_haircut.haircut20
            self.observations = prmt_haircut.observations
            self.comment = prmt_haircut.comment
        else:
            self.id = id
            self.created_date = created_date
            self.modified_date = modified_date
            self.isin = isin
            self.haircut5 = haircut5
            self.haircut10 = haircut10
            self.haircut20 = haircut20
            self.observations = observations
            self.comment = comment

    def __eq__(self, other):
        if not isinstance(other, StatelessHaircut):
            return False
        return (
            self.isin == other.isin and
            self.haircut5 == other.haircut5 and
            self.haircut10 == other.haircut10 and
            self.haircut20 == other.haircut20 and
            self.observations == other.observations and
            self.comment == other.comment
        )

    def __hash__(self):
        return hash((
            self.isin,
            self.haircut5,
            self.haircut10,
            self.haircut20,
            self.observations,
            self.comment
        ))

    def __repr__(self):
        return f"<StatelessHaircut id={self.id}, isin={self.isin}>"
