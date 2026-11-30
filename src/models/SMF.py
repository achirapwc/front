from sqlalchemy.sql import func
from src.extensions import db 

class Smf(db.Model):
    __tablename__ = 'smf'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)

    created_date = db.Column(db.DateTime(timezone=True), nullable=False, server_default=func.now(), index=True)
    modified_date = db.Column(db.DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    isin = db.Column(db.String(12), nullable=True)
    market = db.Column(db.String(50), nullable=True)
    product_currency = db.Column(db.String(3), nullable=True)
    short_name = db.Column(db.String(100), nullable=True)

    issue_date = db.Column(db.Date, nullable=True)
    maturity_date = db.Column(db.Date, nullable=True)
    mifid_date = db.Column(db.Date, nullable=True)

    mifid_product = db.Column(db.String(1), nullable=True)

    nominal = db.Column(db.Float, nullable=True)

    issuer = db.Column(db.String(100), nullable=True)
    global_category = db.Column(db.String(50), nullable=True)
    family_supplier = db.Column(db.String(100), nullable=True)
    subfamily_supplier = db.Column(db.String(100), nullable=True)
    supplier_type = db.Column(db.String(100), nullable=True)
    supplier_category = db.Column(db.String(100), nullable=True)
    product_type = db.Column(db.String(50), nullable=True)
    product_description = db.Column(db.String(100), nullable=True)
    market_code = db.Column(db.String(4), nullable=True)
    guaranteed = db.Column(db.String(1), nullable=True)
