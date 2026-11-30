
from src.extensions import db

class DeadlineUnit(db.Model):
    __tablename__ = 'deadline_unit'

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    name = db.Column(db.String)


    def __init__(self, deadline_unit_id=None):
        if deadline_unit_id is not None:
            self.id = deadline_unit_id