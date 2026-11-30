from datetime import datetime, timezone
from src.extensions import db
from src.models.dto.collateral_dto import CollateralDto  # if needed

class CollateralValuation(db.Model):
    __tablename__ = 'collateral_valuation'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    colleral_id = db.Column(db.Integer, db.ForeignKey('collateral.id', name='COLLATERAL_ID_FK'))
    colleral = db.relationship('Collateral', backref=db.backref('valuations', lazy=True), lazy='joined')

    created_date = db.Column('CreatedDate', db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    modified_date = db.Column('ModifiedDate', db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    collateral_identifier = db.Column(db.String)
    valuation_type = db.Column(db.String)
    appraised_value = db.Column(db.Float)
    appraisal_date = db.Column(db.DateTime(timezone=True))
