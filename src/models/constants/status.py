
from src.extensions import db

class Status(db.Model):
    __tablename__ = 'status'

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    name = db.Column(db.String)

    def __init__(self, id=None):
        self.id = id