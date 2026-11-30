from src.extensions import db
from sqlalchemy import Column, String, Float, DateTime, Sequence
from sqlalchemy.sql import func
from flask import current_app

class PrmtHaircut(db.Model):
    __tablename__ = "prmt_haircut"

    id = Column(
        'id',
        Sequence('prmt_haircut_id_seq', start=1, increment=1),
        primary_key=True
    )

    created_date = Column('CreatedDate', DateTime(timezone=True), server_default=func.now(), nullable=False)
    modified_date = Column('ModifiedDate', DateTime(timezone=True), onupdate=func.now())

    isin = Column(String)
    haircut5 = Column(Float)
    haircut10 = Column(Float)
    haircut20 = Column(Float)
    observations = Column(String)
    comment = Column(String)

    def __init__(self, id=None, created_date=None, modified_date=None, isin=None,
                 haircut5=None, haircut10=None, haircut20=None, observations=None, comment=None):
        try:
            current_app.logger.info("Creando una nueva instancia de PrmtHaircut con ISIN: %s", isin)
            self.id = id
            self.created_date = created_date
            self.modified_date = modified_date
            self.isin = isin
            self.haircut5 = haircut5
            self.haircut10 = haircut10
            self.haircut20 = haircut20
            self.observations = observations
            self.comment = comment
        except Exception as e:
            current_app.logger.error("Error al inicializar PrmtHaircut: %s", e)

    def __eq__(self, other):
        if not isinstance(other, PrmtHaircut):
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
        return hash((self.isin, self.haircut5, self.haircut10, self.haircut20, self.observations, self.comment))
