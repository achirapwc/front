from src.extensions import db

class RiskyProduct(db.Model):
    __tablename__ = 'risky_product'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String, nullable=True)

    def __init__(self, id=None, name=None):
        if id is not None:
            self.id = id
        self.name = name
