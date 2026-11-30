from src.extensions import db

class Periodicity(db.Model):
    __tablename__ = 'periodicity'

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    name = db.Column(db.String)

    def __init__(self, repricing_periodicity_id=None):
        if repricing_periodicity_id is not None:
            self.id = repricing_periodicity_id