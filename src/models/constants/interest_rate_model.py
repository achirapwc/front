from src.extensions import db

class InterestRateMode(db.Model):
    __tablename__ = 'interest_rate_mode'

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    name = db.Column(db.String)

    def __init__(self, interest_rate_mode_id=None):
        if interest_rate_mode_id is not None:
            self.id = interest_rate_mode_id